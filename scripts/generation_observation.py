"""Payload-free generation and acceptance evidence, including unknowns."""
from functools import wraps
import hashlib
import json
import threading
import time
import model_telemetry

_LOCK = threading.RLock()


def local_stop(last_token, eos_ids, output_tokens, requested):
    ids = eos_ids if isinstance(eos_ids, (list, tuple, set)) else [eos_ids]
    if last_token in [x for x in ids if x is not None]:
        return "eos", False
    if output_tokens >= requested:
        return "length", True
    return "unknown", None


def append(context, row):
    if context is None:
        return
    path = context.logs_dir() / "generation_observation.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK, path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def mark_incomplete(context):
    if context is not None:
        context.semantic_incomplete = True


def mark_prevented_items(parsed):
    """#321, D-1036: the items of a reply whose refusal the decoding prevented, each marked as written by a
    model, not promoted and not checked by Python (HONEST-OUTPUT-A), and as a prevented refusal."""
    items = [dict(i, refusal_prevented=True, written_by="model", promoted=False, checked_by_python=False)
             if isinstance(i, dict) else i for i in parsed.get("items", [])]
    return dict(parsed, items=items)


def note_refusals(context, results):
    """#321, D-1036: the run's own count of replies whose refusal was withheld on a last ask and of the
    spans whose refusal was prevented, kept apart from the model's own empty spans (the D-950 empty tag
    rule): counts only, written to run_completion.json and the run summary. Nothing is set when the
    declaration admits the refusal, so a default run records nothing new."""
    if context is None:
        return
    counts = dict(getattr(context, "refusal_counts", None) or {})
    for r in results:
        if not isinstance(r, dict) or not r.get("refusal_withheld"):
            continue
        counts["calls_withheld"] = counts.get("calls_withheld", 0) + 1
        if r.get("refusal_prevented"):
            items = [i for i in ((r.get("parsed") or {}).get("items") or []) if isinstance(i, dict)]
            counts["calls_prevented"] = counts.get("calls_prevented", 0) + 1
            counts["spans_prevented"] = counts.get("spans_prevented", 0) + len(items)
            counts["spans_prevented_empty"] = counts.get("spans_prevented_empty", 0) + sum(
                1 for i in items if i.get("extraction_status") == "empty")
    if counts:
        context.refusal_counts = counts


def note_heading_skips(context, doc_id, span_ids, requests_not_sent):
    """#321, D-1039 (R1): spans Python skipped before any call (no sentence end in their text) are one
    observation row (ids only) and the run's own count, kept apart from the model's own empty spans (the D-950
    empty tag rule) and from refusal_counts. Nothing is written when none was skipped."""
    if context is None or not span_ids:
        return
    append(context, dict(event="heading_span_skip", doc_id=doc_id, span_ids=list(span_ids),
                         requests_not_sent=requests_not_sent, set_by="python", promoted=False, checked_by_python=True))
    counts = dict(getattr(context, "heading_skip_counts", None) or {})
    counts["spans_skipped"] = counts.get("spans_skipped", 0) + len(span_ids)
    counts["requests_not_sent"] = counts.get("requests_not_sent", 0) + requests_not_sent
    context.heading_skip_counts = counts


def observe(function):
    @wraps(function)
    def run(self, *args, **kwargs):
        started = time.perf_counter()
        started_at = model_telemetry.now()
        self._telemetry_phase = kwargs.get('phase')
        self._generation_usage = {}
        self._backend_timing = {}
        self._observed_contract_valid = None
        self._generation_call_id = None
        self._requested_output_budget = None
        result = None
        error_type = None
        location = {}
        try:
            result = function(self, *args, **kwargs)
            import auditor_pairs
            auditor_pairs.stamp_ownership(self, result)
            auditor_pairs.compare(self, result)
            result["generation"] = dict(self._generation_usage)
            if getattr(self,"_optimized_semantics",False) and not hasattr(self,"_source_adapter") and not result.get("ok"):
                mark_incomplete(getattr(self,"run_context",None))
            return result
        except BaseException as exc:
            error_type = type(exc).__name__
            # Same payload-free identity the backend receipt carries: class
            # module, raising frame, innermost project frame. No message text.
            location = {"error_" + k.split("_", 1)[1]: v
                        for k, v in model_telemetry.failure_location(exc).items()}
            raise
        finally:
            u = self._generation_usage
            r = result or {}
            items = (r.get("parsed") or {}).get("items", []) if isinstance(r.get("parsed"), dict) else []
            accepted = bool(r.get("ok")) and u.get("truncated") is False
            row = dict(schema_version=1, agent=self.name, backend=self.backend, model=self.model,
                       call_id=r.get("call_id") or self._generation_call_id, task_id=getattr(self, "_observation_task", None),
                       wave_id=getattr(self, "_observation_wave", None),
                       lane=getattr(self, "_observation_lane", None),
                       phase=kwargs.get("phase"), doc_id=kwargs.get("doc_id"),
                       total_call_seconds=time.perf_counter()-started,
                       backend_success=u.get("backend_success"), input_tokens=u.get("input_tokens"),
                       output_tokens=u.get("output_tokens"),
                       requested_max_output_tokens=u.get("requested_max_output_tokens",self._requested_output_budget),
                       finish_reason=u.get("finish_reason"), truncated=u.get("truncated"),
                       generation_seconds=u.get("generation_seconds"),
                       time_to_first_token_seconds=u.get("time_to_first_token_seconds"),
                       complete_response=None if u.get("truncated") is None else not u["truncated"],
                       contract_valid=self._observed_contract_valid,
                       contract_normalized=list(r.get("contract_normalized") or []),
                       accepted_semantic_output=accepted, output_item_count=len(items),
                       useful_accepted_item_count=len(items) if accepted and not kwargs.get("items_are_advisory") else 0,
                       useful_accepted_tokens=None, semantic_quality="unmeasured",
                       retry_count=getattr(self, "_partition_attempt", 0) if self.backend in
                           {"local_producer","local_auditor","qwen_local"} else u.get("backend_retry_count"),
                       retry_reason=getattr(self, "_partition_retry_reason", None),
                       error_type=error_type, resource_sample_link="audit/execution_topology.jsonl:task_id",
                       **location)
            row.update(u)
            append(getattr(self, "run_context", None), row)
            model_telemetry.call_record(self, result, started, started_at, error_type)
    return run


def prompt_identity(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
