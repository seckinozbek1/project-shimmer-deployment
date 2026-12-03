"""#321 (beta rows 20 and 39), D-947, OPEN_ITEMS 175: the four half-finished tables of the table tool
measurement, both causes, proven on fixtures with no model and no run.

Cause 1 (1872a2acdac6 in both arms, 3fbb76b81239, 43ee685e8150): the compact producer's refusal object,
which its instruction offers and the validator always refuses, was admitted on every ask, the
changed-input retry's own asks included. Those asks are the last a span gets, so a refusal there could
only end the run semantic_incomplete (exit 2). Fix: config/contract_decoding.json last_ask_refusal
"withheld"; semantic_waves.changed_input_retry marks each of its asks `_last_ask`, and
contract_decoding.for_call then decodes it without the refusal (Grammar refusal=False). A first ask
admits it as before, so the refusal still starts the retry; a reply the model would have written anyway
is unchanged; the reply record carries refusal_withheld, and refusal_prevented when the model's own top
token was the refusal. The prompt bytes (EXTRACTION-A) and the validator are unchanged.

D-1036: "withheld" is the operator's switch and ships off ("admitted" is the default, nothing changes). With
it on, a prevented refusal is carried from the decoding record to the items (written by a model, not
promoted, not checked by Python), run_completion.json and the run summary (`refusal_counts`), counted
apart from the model's own empty spans (D-950); a first ask never carries refusal_withheld.

Cause 2 (6643c8e64d5d): LEGAL_ANALYST closed an item without its required verdict; it decoded under no
envelope constraint. Fix: config/envelope_decoding.json declares it (local_producer, no leading key), so
an item cannot close before every required key is written; key order stays the model's.

Each proof: neutralise, fail, restore, pass (scripts/effect_proof.py). `py -3.12 -X utf8
tools/half_finished_tables_checks.py` runs them by hand; the gate runs check() (check 808).
"""
from __future__ import annotations

import asyncio
import ast
import contextlib
import json
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bounded_extraction as extraction  # noqa: E402
import compact_contracts  # noqa: E402
import hashlib  # noqa: E402
import contract_decoding as cd  # noqa: E402
import contract_decoding_checks as base  # noqa: E402
import envelope_decoding_checks as env  # noqa: E402
import execution_topology as topology  # noqa: E402
import generation_observation  # noqa: E402
import orchestrator  # noqa: E402
import run_completion  # noqa: E402
import semantic_waves as waves  # noqa: E402
from agent_wrapper import AgentWrapper, CallResult  # noqa: E402
from effect_proof import prove_effect  # noqa: E402
from report_recommendations_checks import RecommendationChecks, SOURCE  # noqa: E402

GREEDY = {"do_sample": False, "num_beams": 1, "use_cache": True}
REFUSAL = cd.canonical({"items": [], "status": "refused"})


_SHIPPED_DECLARATION = cd.declaration
# The shipped default is "admitted" (D-1036); "withheld" is the operator's switch. A proof that needs the
# switch on declares it through DECLARED, so a neutraliser can set it back without fighting the observation.
DECLARED = [cd.LAST_ASK_WITHHELD]
# R1 (D-1039): the heading span skip as this proof declares it; shipped "off".
DECLARED_SKIP = [cd.HEADING_SKIP_OFF]


def declared_declaration(root=None):
    """The shipped declaration with last_ask_refusal as this proof declares it (DECLARED[0])."""
    spec, digest = _SHIPPED_DECLARATION(root)
    return dict(spec, last_ask_refusal=DECLARED[0], heading_span_skip=DECLARED_SKIP[0]), digest


def switched_on():
    """The operator's switch on: last_ask_refusal "withheld" read at call time."""
    return patch.object(cd, "declaration", declared_declaration)


@contextlib.contextmanager
def declared(last_ask, skip):
    """The shipped declaration with last_ask_refusal and heading_span_skip as named, read at call time."""
    before = DECLARED[0], DECLARED_SKIP[0]
    DECLARED[0], DECLARED_SKIP[0] = last_ask, skip
    try:
        with patch.object(cd, "declaration", declared_declaration):
            yield
    finally:
        DECLARED[0], DECLARED_SKIP[0] = before


def skip_never():
    """Neutraliser: every span counts as holding a sentence end (nothing is ever skipped)."""
    return patch.object(waves, "span_holds_sentence_end", lambda span: True)


def skip_everything():
    """Neutraliser: no span counts as holding a sentence end (every span is skipped)."""
    return patch.object(waves, "span_holds_sentence_end", lambda span: False)


def skip_ascii_only():
    """Neutraliser: a sentence end is an ASCII full stop, question mark or exclamation mark only."""
    return patch.object(waves, "span_holds_sentence_end", lambda span: any(c in ".?!" for c in span.text))


def skip_forced_on():
    """Neutraliser: the switch reads on whatever the declaration says."""
    return patch.object(cd, "skips_heading_spans", lambda root=None: True)


def skip_not_counted():
    return patch.object(generation_observation, "note_heading_skips", lambda *a, **k: None)


def skip_unmarked():
    """Neutraliser: the skipped item carries no set_by, promoted or checked_by_python."""
    real = waves.python_skipped_result

    def unmarked(skipped, document_id):
        out = real(skipped, document_id)
        for i in out["parsed"]["items"]:
            for key in ("set_by", "promoted", "checked_by_python", "heading_span_skipped"):
                i.pop(key, None)
        return out
    return patch.object(waves, "python_skipped_result", unmarked)


class withholding_off:
    """Neutraliser: the declaration says "admitted" (the shipped default, the language before #321)."""

    def __enter__(self):
        DECLARED[0] = cd.LAST_ASK_ADMITTED

    def __exit__(self, *exc):
        DECLARED[0] = cd.LAST_ASK_WITHHELD
        return False


def withholding_always():
    """Neutraliser: every ask counts as a last ask (a first ask would decode without the refusal too)."""
    return patch.object(cd, "withholds_refusal", lambda wrapper, spec: spec.get("last_ask_refusal") == cd.LAST_ASK_WITHHELD)


def marks_not_carried():
    return patch.object(generation_observation, "mark_prevented_items", lambda parsed: parsed)


def counts_not_noted():
    return patch.object(generation_observation, "note_refusals", lambda context, results: None)


def withholding_removed():
    return patch.object(cd, "withholds_refusal", lambda wrapper, spec: False)


def producer_wrapper(last_ask):
    """A compact producer call as bind_producer leaves it, a last ask or a first one."""
    owned, citable = base.owned_spans()
    wrapper = SimpleNamespace(name="PROCESSOR", backend="local_producer", _compact_messages=("system", "user"),
                              _owned_source_spans=tuple(owned), _compact_grounding=citable)
    if last_ask:
        wrapper._last_ask = True
    return wrapper, owned, citable


def decode_producer(last_ask, intended):
    """The stand-in model writing `intended` (the valid reply ranked next) under the constraint
    contract_decoding.for_call builds for the call: (reply, the validator's reason, the record)."""
    tok = base.FixtureTokenizer()
    wrapper, owned, citable = producer_wrapper(last_ask)
    model = base.StandInModel(tok, intended, base.VALID)
    prompt = tok("<prompt>")["input_ids"]
    constraint = cd.for_call(wrapper, tok, prompt.shape[1], [base.EOS])
    out = model.generate(prompt, base.CAP, eos_token_id=[base.EOS], **constraint.generate_kwargs())
    reply = tok.decode(out[0, prompt.shape[1]:].tolist())
    return reply, base.reason(reply, owned, citable), dict(constraint.record)


def observe_token_level():
    """A last ask whose model would refuse writes its next valid reply, recorded as such; a valid
    reply is unchanged with no intervention; a first ask still writes the refusal."""
    out = {}
    for label, last_ask, intended in (("last_ask_refusing", True, REFUSAL), ("last_ask_valid", True, base.VALID),
                                      ("first_ask_refusing", False, REFUSAL)):
        with switched_on():
            reply, why, record = decode_producer(last_ask, intended)
        out[label] = dict(reply=("valid" if reply == base.VALID else "refusal" if reply == REFUSAL else reply),
                          validator=("accepted" if why is None else "refusal refused" if "refusal is not acceptance" in why
                                     else why[:60]), interventions=record["interventions"],
                          withheld=record.get("refusal_withheld", False), prevented=record.get("refusal_prevented", False))
    return out


EXPECTED_TOKEN_LEVEL = {
    "last_ask_refusing": dict(reply="valid", validator="accepted", interventions=1, withheld=True, prevented=True),
    "last_ask_valid": dict(reply="valid", validator="accepted", interventions=0, withheld=True, prevented=False),
    "first_ask_refusing": dict(reply="refusal", validator="refusal refused", interventions=0, withheld=False,
                               prevented=False),
}

# LEGAL_ANALYST's failed reply in 6643c8e64d5d, shape kept (no verdict), its words invented.
LA_ITEM = dict(claim_id="CONV-001", confident="CONFIDENT", kind="finding", ref="REF-0015", ref_ids=["REF-0015"],
               reasoning="The figure is below the band in the operational document.", relation="moved_toward",
               record_verdict="ok", rule_id="CONV-001", unit_id="Row 5", value_a=-0.009, value_b=-0.019)
LA_NO_VERDICT = env.envelope("LEGAL_ANALYST", [LA_ITEM])
LA_VERDICT_LAST = LA_NO_VERDICT[:-3] + ', "verdict": "THIN"}]}'


def observe_legal_analyst():
    """LEGAL_ANALYST on local_producer through contract_decoding.for_envelope: the model's reply
    without verdict, the same reply with verdict written last ranked next."""
    tok = env.EnvelopeTokenizer()
    wrapper = SimpleNamespace(name="LEGAL_ANALYST", backend="local_producer", contract=None)
    model = base.StandInModel(tok, LA_NO_VERDICT, LA_VERDICT_LAST)
    prompt = tok("<prompt>")["input_ids"]
    constraint = cd.for_envelope(wrapper, tok, prompt.shape[1], [base.EOS])
    extra = constraint.generate_kwargs() if constraint is not None else {}
    out = model.generate(prompt, env.CAP, eos_token_id=[base.EOS], **extra)
    reply = tok.decode(out[0, prompt.shape[1]:].tolist())
    valid_unchanged = cd.envelope_accepts(*env.contract_of("LEGAL_ANALYST"), LA_VERDICT_LAST)
    return dict(constrained=constraint is not None, reply_has_verdict=reply == LA_VERDICT_LAST,
                reasons=env.reasons("LEGAL_ANALYST", reply), valid_in_language=valid_unchanged)


EXPECTED_LEGAL_ANALYST = dict(constrained=True, reply_has_verdict=True, reasons=[], valid_in_language=True)


def without_legal_analyst():
    real = cd.envelope_declaration

    def declaration(root=None):
        spec, digest = real(root)
        return dict(spec, agents={k: v for k, v in spec["agents"].items() if k != "LEGAL_ANALYST"}), digest
    return patch.object(cd, "envelope_declaration", declaration)


# R1 (D-1039): a table modelled on 1872a2acdac6: the heading span s0 (18 characters, no sentence end) and the
# passage span s12 (a caption sentence). Ledger: s0 is span 0, s12 is span 1.
CAPTION = "Head case comparisons while talking. Excluded values reflect comparisons after excluding high motion TRs."
TABLE = "# D-1872a2acdac6\n\n## T\n" + CAPTION + "\n"
TABLE_ZH = "# D-1872a2acdac6\n\n## T\n" + "\u8fd9\u662f\u4e00\u4e2a\u8bf4\u660e\u53e5\u5b50\u3002" + "\n"
TABLE_HI = "# D-1872a2acdac6\n\n## T\n" + "\u092f\u0939 \u090f\u0915 \u0935\u093e\u0915\u094d\u092f \u0939\u0948\u0964" + "\n"
NEVER_REFUSED = lambda spans: set()   # noqa: E731
BOTH_REFUSED = lambda spans: {extraction.wire_id(s) for s in spans[:2]}   # noqa: E731
EMPTY_MODEL = [0, "empty", None, None, None]


class HalfFinishedTablesChecks(RecommendationChecks):
    """Reuses the bounded-mechanism fixtures (run context, bus, constitution, contracts, live
    wrappers and the live pipeline._run_one); only the tests named in TESTS run here."""

    evidence = []

    def prove(self, name, observe, expected, neutralise):
        HalfFinishedTablesChecks.evidence.append(prove_effect(
            name=name, validate=lambda: True, observe=observe,
            check=lambda: ("PASS" if observe() == expected else "FAIL", name), neutralise=neutralise))

    def _live_run(self, text, target_of, declaring):
        """The live _run_one on a fixture source. `target_of(spans)` names the wire ids whose ask is refused
        whenever the grammar admits the refusal; `declaring` is the declaration context (DECLARED values).
        Each dispatch answers as the constrained model can: the refusal when for_call's grammar admits it, else one
        empty item per owned alias. Returns the result, the spans, each ask touching the target (as _table_run
        reports it) and every ask as (span indices, SHA-256 of the user bytes)."""
        self.setUp()
        spans = extraction.ledger(text, "fixture")
        self.assertEqual(compact_contracts.request_size(), 2)
        target = target_of(spans)
        index = {extraction.wire_id(s): i for i, s in enumerate(spans)}
        tree = ast.parse((ROOT / "scripts/pipeline.py").read_text(encoding="utf-8"))
        fn = next(x for x in tree.body if isinstance(x, ast.AsyncFunctionDef) and x.name == "_run_one")
        namespace = dict(semantic_waves=waves, asyncio=asyncio, time=time,
                         _is_local_profile=lambda: False, _emit_progress=lambda **k: None)
        exec(compile(ast.Module(body=[fn], type_ignores=[]), "live_run_one", "exec"), namespace)
        runtime = self.runtime(1)
        asks, raw = [], []

        def dispatch(instance, stable, dynamic="", **kwargs):
            asked = [s["alias"] for s in json.loads(dynamic)["source_spans"]]
            raw.append(([index[a] for a in asked], hashlib.sha256(dynamic.encode("utf-8")).hexdigest()))
            constraint = cd.for_call(instance, base.FixtureTokenizer(), 1, [0])
            admitted = constraint.processor.grammar.refusal_admitted
            refuses = admitted and bool(target & set(asked))
            if set(asked) & target:
                asks.append(dict(spans=[index[a] for a in asked], refusal_admitted=admitted,
                                 withheld=constraint.record.get("refusal_withheld", False), refused=refuses))
            body = dict(items=[], status="refused") if refuses else dict(items=[dict(
                span=a, claims=[], questions=[], uncertainty=[], status="empty", refs=[])
                for a in asked if a in set(constraint.processor.grammar.contract.aliases)])
            record = dict(constraint.record)
            if not admitted and bool(target & set(asked)):   # the model's own top token was the refusal
                record["refusal_prevented"] = True
            r = CallResult(instance.backend, instance.model, json.dumps(body), usage=dict(
                truncated=False, output_tokens=12, requested_max_output_tokens=80, decoding_kwargs=dict(GREEDY),
                decoding_constraint=record))
            instance._record_cost(r)
            return r

        async def one(wrapper):
            return await namespace["_run_one"](wrapper, dict(document_id="fixture", document_text=text), "fixture")
        state = topology.ACTIVE.set(runtime)
        try:
            with patch.object(AgentWrapper, "dispatch", dispatch), declaring:
                result = asyncio.run(one(runtime.attach(self.wrapper())))
        finally:
            topology.ACTIVE.reset(state)
        self.last_context = self.ctx
        return result, spans, asks, raw

    def _table_run(self, switched=True):
        """The live _run_one on a fixture source whose first two-span request is refused on every ask
        that admits the refusal (the tables' s0 and s12 under deterministic decoding). Returns the document's
        completeness and each ask's shape.
        `switched`: the operator's switch ("withheld") is on; off, the shipped default "admitted" governs.
        The mark and the counts of a prevented refusal are read at the end (D-1036)."""
        text = SOURCE * 3                       # seven spans; the first request owns spans 0 and 1
        result, spans, asks, _ = self._live_run(
            text, lambda sp: {extraction.wire_id(s) for s in sp[:2]},
            switched_on() if switched else contextlib.nullcontext())
        items = (result.get("parsed") or {}).get("items") or []
        owned = sorted(i["source_span_id"] for i in items)
        marked = sorted(([k for k, sp in enumerate(spans) if sp.id == i["source_span_id"]][0], i.get("written_by"), i.get("promoted"), i.get("checked_by_python"))
                        for i in items if i.get("refusal_prevented"))
        return dict(complete=bool(result["ok"]), every_span_once=owned == sorted(s.id for s in spans), asks=asks,
                    marked=[list(m) for m in marked], counts=dict(getattr(self.ctx, "refusal_counts", None) or {}))

    def _skip_run(self, text, skip_on, refused=NEVER_REFUSED, last_ask=cd.LAST_ASK_ADMITTED):
        """R1 (D-1039): the live _run_one with the heading span skip as named and the shipped last_ask_refusal
        "admitted": completeness, each ask (span indices) and whether its user bytes are the validated builder's own
        for those spans (EXTRACTION-A), each item (span, status, set_by, promoted, checked_by_python) and the two counts."""
        state = declared(last_ask, cd.HEADING_SKIP_ON if skip_on else cd.HEADING_SKIP_OFF)
        result, spans, _, raw = self._live_run(text, refused, state)
        items = sorted([next(k for k, sp in enumerate(spans) if sp.id == i["source_span_id"]), i.get("extraction_status"),
                        i.get("set_by"), i.get("promoted"), i.get("checked_by_python")]
                       for i in (result.get("parsed") or {}).get("items") or [])
        builder = [compact_contracts.validated_messages(text, tuple(spans[k] for k in idx), spans, [])[1]
                   for idx, _ in raw]
        return dict(complete=bool(result["ok"]), asks=[idx for idx, _ in raw],
                    user_bytes_as_builder=[hashlib.sha256(b.encode("utf-8")).hexdigest() == h
                                           for b, (_, h) in zip(builder, raw)],
                    items=items, heading_skip_counts=dict(getattr(self.ctx, "heading_skip_counts", None) or {}),
                    refusal_counts=dict(getattr(self.ctx, "refusal_counts", None) or {}),
                    partition_calls_without_id=sum(1 for c in result.get("partition_calls", []) if c is None))

    def _off_run(self):
        return self._skip_run(TABLE, False)

    def _on_run(self):
        return self._skip_run(TABLE, True)

    def _sentences_run(self):
        """(c) every span holds a sentence end: switched on, the asks are the off asks, byte for byte."""
        return dict(on=self._skip_run(SOURCE * 3, True), off=self._skip_run(SOURCE * 3, False))

    def _non_latin_run(self):
        """(d) a caption in Chinese (a wide full stop) and in Hindi (a danda) is still sent; the heading span is not."""
        return dict(zh=self._skip_run(TABLE_ZH, True), hi=self._skip_run(TABLE_HI, True))

    def _incomplete_run(self, on=True):
        """(e) the 1872a2acdac6 shape: s0 and s12 both refused wherever the refusal is admitted (shipped default)."""
        return self._skip_run(TABLE, on, BOTH_REFUSED)

    def _skip_records(self):
        """(b) the skip's own count reaches run_completion.json and the run summary, apart from refusal_counts."""
        out = {}
        for label, on in (("on", True), ("off", False)):
            self._skip_run(TABLE, on)
            record, summary, text = self._render_records(self.last_context)
            out[label] = dict(completion=record.get("heading_skip_counts"), summary=summary.get("heading_skip_counts"),
                              summary_section="Spans skipped by Python before any call" in text,
                              refusal_counts=[record.get("refusal_counts"), summary.get("refusal_counts")])
        return out

    def _dev_prompt_hashes(self):
        """(f) check 263's own reading (ordinary_final_correction_checks.check_grounding: the DEV rows reproduce
        the protocol's prompt SHA-256 values) with the skip switched on."""
        import ordinary_final_correction_checks as grounding
        with declared(cd.LAST_ASK_ADMITTED, cd.HEADING_SKIP_ON):
            return grounding.check_grounding()[0]

    EXPECTED_OFF = dict(complete=True, asks=[[0, 1]], user_bytes_as_builder=[True],
                        items=[[0, "empty", None, None, None], [1, "empty", None, None, None]],
                        heading_skip_counts={}, refusal_counts={}, partition_calls_without_id=0)
    EXPECTED_ON = dict(complete=True, asks=[[1]], user_bytes_as_builder=[True],
                       items=[[0, "empty", "python", False, True], [1, "empty", None, None, None]],
                       heading_skip_counts=dict(spans_skipped=1, requests_not_sent=0), refusal_counts={},
                       partition_calls_without_id=0)
    EXPECTED_SKIP_RECORDS = dict(
        on=dict(completion=dict(spans_skipped=1, requests_not_sent=0), summary=dict(spans_skipped=1, requests_not_sent=0),
                summary_section=True, refusal_counts=[None, None]),
        off=dict(completion=None, summary=None, summary_section=False, refusal_counts=[None, None]))
    EXPECTED_INCOMPLETE = dict(complete=False, asks=[[1], [0, 1]], user_bytes_as_builder=[True, True],
                               items=[[0, "empty", "python", False, True]],
                               heading_skip_counts=dict(spans_skipped=1, requests_not_sent=0), refusal_counts={},
                               partition_calls_without_id=0)

    EXPECTED_TABLE_RUN = dict(complete=True, every_span_once=True, asks=[
        dict(spans=[0, 1], refusal_admitted=True, withheld=False, refused=True),
        dict(spans=[0], refusal_admitted=False, withheld=True, refused=False),
        dict(spans=[1], refusal_admitted=False, withheld=True, refused=False)],
        marked=[[0, "model", False, False], [1, "model", False, False]],
        counts=dict(calls_prevented=2, calls_withheld=2, spans_prevented=2, spans_prevented_empty=2))

    def _default_run(self):
        """The same run with nothing switched on: the refusal is admitted on every ask, so the model's refusal
        stands and ends the document incomplete as before D-947; no item is marked, no count is written."""
        run = self._table_run(switched=False)
        return dict(complete=run["complete"], marked=run["marked"], counts=run["counts"],
                    withheld=[a["withheld"] for a in run["asks"]], admitted=[a["refusal_admitted"] for a in run["asks"]])

    EXPECTED_DEFAULT_RUN = dict(complete=False, marked=[], counts={}, withheld=[False, False, False],
                                admitted=[True, True, True])

    def _render_records(self, ctx):
        """run_completion.json's record and the run summary (its dict and its Markdown) of a finished fixture run."""
        completion = run_completion.RunCompletion.__new__(run_completion.RunCompletion)
        completion.run_context, completion.cpu_start = ctx, time.process_time()
        completion.resource_sampler = SimpleNamespace(close=lambda: None)
        completion.record = dict(reached_end=True)
        completion._write = lambda: None
        with patch.object(run_completion.model_telemetry, "emit", lambda *a, **k: None), \
                patch.object(run_completion.model_telemetry, "recompute", lambda *a, **k: None):
            completion.finish(0)
        summary_path = Path(self.temp.name) / "run_summary.md"
        ctx.run_summary_path = lambda: summary_path
        fake = SimpleNamespace(
            bus=SimpleNamespace(summarize=lambda: {}, query=lambda **k: []),
            constitution=SimpleNamespace(seed_laws=list, task_force_laws=list, precedents=list, amendments=list),
            list_input_documents=lambda: [], task_forces={}, block_gate=SimpleNamespace(blocks={}),
            _collect_memory_stats=lambda: None, run_context=ctx, _post_orchestrator=lambda **k: None)
        summary = orchestrator.TopOrchestrator.run_summary(fake)
        return completion.record, summary, summary_path.read_text(encoding="utf-8")

    def _records(self):
        """The counts the run kept (a prevented refusal) reach run_completion.json and the run summary, as their
        own `refusal_counts`, never inside the model's own empties; a default run writes neither."""
        out = {}
        for label, switched in (("switched_on", True), ("default", False)):
            self._table_run(switched=switched)
            record, summary, text = self._render_records(self.last_context)
            out[label] = dict(completion=record.get("refusal_counts"), summary=summary.get("refusal_counts"),
                              summary_section="Refusals prevented in decoding" in text)
        return out

    _COUNTS = dict(calls_prevented=2, calls_withheld=2, spans_prevented=2, spans_prevented_empty=2)
    EXPECTED_RECORDS = dict(switched_on=dict(completion=_COUNTS, summary=_COUNTS, summary_section=True),
                            default=dict(completion=None, summary=None, summary_section=False))

    def test_01_a_refused_table_request_completes_on_its_last_asks(self):
        self.assertEqual(self._table_run(), self.EXPECTED_TABLE_RUN)
        self.prove("refusal_withheld_on_the_changed_input_retry", self._table_run, self.EXPECTED_TABLE_RUN,
                   withholding_removed)
        self.prove("declaration_governs_the_last_ask", self._table_run, self.EXPECTED_TABLE_RUN, withholding_off)
        # (c) first asks never carry refusal_withheld: were every ask a last ask, the first would
        self.prove("first_asks_never_carry_refusal_withheld", self._table_run, self.EXPECTED_TABLE_RUN, withholding_always)

    def test_05_a_prevented_refusal_is_marked_and_counted_apart(self):
        """(b) with "withheld", the prevented refusal reaches the items (model-written, not promoted, not
        checked by Python) and run_completion.json and the run summary as their own count; (a) with the
        shipped default "admitted" nothing changes."""
        self.assertEqual(self._table_run()["marked"], self.EXPECTED_TABLE_RUN["marked"])
        self.assertEqual(self._default_run(), self.EXPECTED_DEFAULT_RUN)
        self.prove("prevented_refusal_marks_its_items", self._table_run, self.EXPECTED_TABLE_RUN, marks_not_carried)
        self.prove("prevented_refusal_counted_apart", self._table_run, self.EXPECTED_TABLE_RUN, counts_not_noted)
        self.assertEqual(self._records(), self.EXPECTED_RECORDS)
        self.prove("counts_reach_run_completion_and_summary", self._records, self.EXPECTED_RECORDS, counts_not_noted)
        self.prove("default_admitted_changes_nothing", self._default_run, self.EXPECTED_DEFAULT_RUN, switched_on)

    def test_06_heading_span_skip_off_is_byte_identical(self):
        """(a) off (the shipped default): the asks, their bytes, the items and the records are those of the run without
        the rule; the whole request, the heading span included, is sent."""
        self.assertEqual(self._off_run(), self.EXPECTED_OFF)
        self.prove("heading_skip_off_changes_nothing", self._off_run, self.EXPECTED_OFF, skip_forced_on)

    def test_07_a_heading_only_span_is_skipped_marked_and_counted(self):
        """(b) on: s0, which holds no sentence end, is not sent, is an empty item set by Python, not promoted,
        checked by Python, counted apart from the model's empties and from refusal_counts, and the count reaches
        run_completion.json and the run summary; the passage span is sent alone, as the builder writes it."""
        self.assertEqual(self._on_run(), self.EXPECTED_ON)
        self.prove("heading_span_skipped_before_the_call", self._on_run, self.EXPECTED_ON, skip_never)
        self.prove("skipped_span_marked_set_by_python", self._on_run, self.EXPECTED_ON, skip_unmarked)
        self.prove("skipped_span_counted", self._on_run, self.EXPECTED_ON, skip_not_counted)
        self.assertEqual(self._skip_records(), self.EXPECTED_SKIP_RECORDS)
        self.prove("skip_count_reaches_completion_and_summary", self._skip_records, self.EXPECTED_SKIP_RECORDS,
                   skip_not_counted)

    def test_08_a_span_with_a_sentence_is_still_sent(self):
        """(c) every span of the document holds a sentence end: on, nothing is skipped and the run is the off run."""
        run = self._sentences_run()
        self.assertEqual(run["on"], run["off"])
        self.assertEqual(run["on"]["asks"], [[0, 1], [2, 3], [4, 5], [6]])
        self.assertEqual(run["on"]["heading_skip_counts"], {})
        self.prove("a_span_with_a_sentence_is_sent", lambda: self._sentences_run()["on"], run["off"], skip_everything)

    def test_09_a_non_latin_sentence_is_left_alone(self):
        """(d) the sentence form is read in any script (sentence_split): a Chinese or Hindi caption is sent."""
        run = self._non_latin_run()
        for script in ("zh", "hi"):
            self.assertEqual(run[script], self.EXPECTED_ON)
        for text in (TABLE_ZH, TABLE_HI, "\u0647\u0630\u0627 \u0646\u0635\u061f", "\u0391\u03b3\u03ac\u03c0\u03b7\u037e"):
            self.assertTrue(waves.span_holds_sentence_end(SimpleNamespace(text=text)))
        self.assertFalse(waves.span_holds_sentence_end(SimpleNamespace(text="# D-1872a2acdac6\n\n")))
        self.prove("a_non_latin_sentence_is_left_alone", self._non_latin_run, run, skip_ascii_only)

    def test_10_a_refused_passage_span_stays_refused(self):
        """(e) a fixture modelled on 1872a2acdac6: s0 is skipped by Python, s12 (the passage) is refused on its first
        ask and again on the retry, which re-asks it with the span before it (never skipped after a refusal): the
        document still ends incomplete, with the refusal admitted as shipped. The skip completes nothing alone."""
        self.assertEqual(self._incomplete_run(), self.EXPECTED_INCOMPLETE)
        off = self._incomplete_run(on=False)
        self.assertFalse(off["complete"])
        self.assertEqual(off["asks"], [[0, 1], [0], [1]])
        withheld = patch.object(cd, "withholds_refusal", lambda wrapper, spec: bool(getattr(wrapper, "_last_ask", False)))
        self.prove("a_refused_passage_span_still_ends_incomplete", self._incomplete_run, self.EXPECTED_INCOMPLETE,
                   lambda: withheld)

    def test_11_dev_prompt_hashes_are_unchanged(self):
        """(f) check 263's reading, the DEV rows' prompt SHA-256 values, holds with the skip switched on."""
        self.assertEqual(self._dev_prompt_hashes(), "PASS")
        self.prove("dev_prompt_hashes_unchanged_with_the_skip_on", self._dev_prompt_hashes, "PASS",
                   lambda: patch.object(compact_contracts, "canonical", lambda value: json.dumps(
                       value, sort_keys=True, separators=(", ", ": "), ensure_ascii=False)))

    def test_02_token_level(self):
        self.assertEqual(observe_token_level(), EXPECTED_TOKEN_LEVEL)
        self.prove("last_ask_writes_the_next_valid_reply_and_records_it", observe_token_level, EXPECTED_TOKEN_LEVEL,
                   withholding_removed)

    def test_03_legal_analyst_cannot_close_an_item_without_its_verdict(self):
        self.assertEqual(observe_legal_analyst(), EXPECTED_LEGAL_ANALYST)
        self.prove("legal_analyst_under_the_envelope_constraint", observe_legal_analyst, EXPECTED_LEGAL_ANALYST,
                   without_legal_analyst)
        # unconstrained, the stand-in writes the 6643 failure and the validator names it
        with without_legal_analyst():
            self.assertEqual(observe_legal_analyst()["reasons"], ["items[0].verdict"])

    def test_04_declarations(self):
        spec, _ = cd.declaration()
        self.assertEqual(spec["last_ask_refusal"], cd.LAST_ASK_ADMITTED)   # the shipped default (D-1036)
        self.assertIn(cd.canonical(spec["refusal"]), compact_contracts.PRODUCER)   # the prompt still offers it
        (Path(self.temp.name) / "config").mkdir()
        (Path(self.temp.name) / cd.DECLARATION).write_text(json.dumps(dict(spec, last_ask_refusal="sometimes")),
                                                          encoding="utf-8")
        with self.assertRaises(RuntimeError):
            cd.declaration(self.temp.name)
        self.assertEqual(spec["heading_span_skip"], cd.HEADING_SKIP_OFF)   # R1 ships off (D-1039)
        self.assertFalse(cd.skips_heading_spans())
        (Path(self.temp.name) / cd.DECLARATION).write_text(json.dumps(dict(spec, heading_span_skip="maybe")),
                                                          encoding="utf-8")
        with self.assertRaises(RuntimeError):
            cd.declaration(self.temp.name)
        row = cd.envelope_declaration()[0]["agents"]["LEGAL_ANALYST"]
        self.assertEqual(row, {"backend": "local_producer", "leading_keys": []})


TESTS = ("test_01_a_refused_table_request_completes_on_its_last_asks", "test_02_token_level",
         "test_03_legal_analyst_cannot_close_an_item_without_its_verdict", "test_04_declarations",
         "test_05_a_prevented_refusal_is_marked_and_counted_apart",
         "test_06_heading_span_skip_off_is_byte_identical", "test_07_a_heading_only_span_is_skipped_marked_and_counted",
         "test_08_a_span_with_a_sentence_is_still_sent", "test_09_a_non_latin_sentence_is_left_alone",
         "test_10_a_refused_passage_span_stays_refused", "test_11_dev_prompt_hashes_are_unchanged")


def check():
    HalfFinishedTablesChecks.evidence = []
    result = unittest.TestResult()
    unittest.TestSuite(HalfFinishedTablesChecks(name) for name in TESTS).run(result)
    if not result.wasSuccessful():
        problems = [str(c).split(" ")[0] + ": " + str(e).strip().splitlines()[-1][:200]
                    for c, e in result.failures + result.errors]
        return "FAIL", "; ".join(problems[:4])
    return "PASS", ("%d proofs, each neutralise, fail, restore, pass, no model (#321, D-947): a two-span request "
                    "refused on its first ask completes on the changed-input retry's own asks, which decode without "
                    "the refusal (recorded refusal_withheld, and refusal_prevented where the model chose it), while "
                    "a first ask still admits it and a valid reply is unchanged; last_ask_refusal admitted restores "
                    "the earlier language and is the shipped default (D-1036); a prevented refusal reaches the items (model-written, never promoted), run_completion and the run summary as its own count, apart from the model's empties, and a default run writes none of it; LEGAL_ANALYST cannot close an item before its verdict; "
                    "R1 (D-1039, shipped off): a span with no sentence end is skipped in Python before any call, marked set_by python and counted apart (heading_skip_counts), a span with a sentence in any script is still sent with the builder's own bytes, a refused passage span still ends the document incomplete, the DEV prompt SHA-256 values are unchanged, and off is byte for byte the earlier run"
                    % len(HalfFinishedTablesChecks.evidence))


def main():
    status, detail = check()
    for proof in HalfFinishedTablesChecks.evidence:
        print(proof["name"], proof["status"])
    print(status, detail)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
