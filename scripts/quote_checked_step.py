"""The quote-checked system inside one product run: phase B (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md, D-1150, D-1152).

After the review phase and before amendments are rendered, Python runs the quote gate per (document, rule) over the
run's typed records on the bus, with benchmark/baselines/quote_read.py's own code (`shimmer_system.gate`, which is
`quote_gate_detail`; the counts beside it use quote_read's `run_records`, `item_findings`, `finding_passes` and
`norm`): no second copy of the rule lives here. A rule with at least one passing finding is resolved; any other rule
is unresolved. For each unresolved (document, rule) exactly one call is made: the doc_judge question of DOCJUDGE-A
(`doc_judge.render_user` over benchmark/baselines/doc_judge_prompt.json, its reply read by `doc_judge.parse_reply`
and `screen`), asked of the agent whose contract declares the task `doc_judge` (JUDGE) on its own registered model,
which is the bare open model B1 runs (local_auditor, base checkpoint, no adapter), through the caller's `ask` (the
pipeline's narrow call: masking, the reply record, the decoding policy). Resolved rules make no call. Each row
records the SHA-256 of the question as sent (after masking), the model the call reported and the adapter state
the backend reported (`adapter_state`). The reviewed document shows each unresolved rule's bare answer through the
document's pairing record (`PAIRING_KEY`, filled by the pipeline from `display`; reviewed_document.py renders it).

The outcome is recorded, never promoted: a resolved rule is marked quote checked; an unresolved rule's bare outcome
is marked as the bare model's answer, model-written and not checked by Python (HONEST-OUTPUT-A), and Shimmer's
unpassed findings stay on the bus as they were. Nothing here writes a Finding, an amendment or the bus. The record is
`<run>/audit/quote_gate.json`: per document and rule the finding counts, resolved or not, and the bare call's reply
record id, outcome, class and screen; ids, counts and labels only, never a quote or a reply text.

Runs only when `shimmer_system.in_run_decision` says so (quote_checked, `in_run_step: on`, the ratifying amendment
present); the pipeline makes that decision at boot. Python only, apart from the calls `ask` makes.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_BASELINES = ROOT / "benchmark" / "baselines"
if str(_BASELINES) not in sys.path:
    sys.path.insert(0, str(_BASELINES))

import shimmer_system  # noqa: E402
from decoding_policy import LOCAL_BACKENDS  # noqa: E402  (the one list of local backends)

TASK = "doc_judge"
FORM = "reply"
RECORD_FILE = "quote_gate.json"
SCHEMA = "quote-gate-v1"
RESOLVED, UNRESOLVED, REFUSED = "resolved", "unresolved", "refused"
CHECKED_MARK = "quote checked"
BARE_MARK = "the bare model's answer: model-written, not checked by Python, never promoted"
NOT_PROMOTED = "not_promoted"
PAIRING_KEY = "quote_gate"           # the rows the reviewed document shows, on the document's pairing record
NOT_A_FILE_NAME = "the document id is not a plain file name"
DUPLICATE_RULE_ID = "two rules carry this rule id"
ADAPTER_NOT_OBSERVED = "not observed"


class StepRefused(RuntimeError):
    """The step cannot run as declared; one line, no document text."""


def boot_refusal(root):
    """With the step on, what boot refuses before any model call (one line), or None: the contract declaring the
    task (`bare_agent` over <root>/config) and the doc_judge question's config (`doc_judge.load_config`)."""
    root = Path(root)
    try:
        registry = json.loads((root / "config" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
        contracts = json.loads((root / "config" / "agent_contracts.json").read_text(encoding="utf-8"))["contracts"]
        bare_agent(registry, contracts)
    except StepRefused as exc:
        return "quote_checked_step refused: %s" % exc
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return "quote_checked_step refused: the registry or the contracts are not readable (%s)" % type(exc).__name__
    try:
        _doc_judge().load_config()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return "quote_checked_step refused: the doc_judge question's config is not readable (%s)" % type(exc).__name__
    return None


def adapter_state(identity):
    """The adapter state a call's backend reported (`AgentWrapper._model_identity`): "off" when it names no adapter,
    "on:<sha256>" when it names one, "not observed" when the backend reported none."""
    if not isinstance(identity, dict):
        return ADAPTER_NOT_OBSERVED
    sha, checkpoint = identity.get("adapter_sha256"), identity.get("adapter_checkpoint")
    return "off" if not sha and not checkpoint else "on:%s" % (sha or checkpoint)


def plain_file_name(doc_id):
    return bool(doc_id) and doc_id not in (".", "..") and Path(doc_id).name == doc_id and "\\" not in doc_id


def _tasks(contract):
    block = (contract or {}).get("judge")
    return (block.get("tasks") or {}) if isinstance(block, dict) else {}


def bare_agent(registry, contracts):
    """The one registered agent whose contract declares the task doc_judge in the reply form; it is asked on its own
    registered model (JUDGE: the local_auditor model and base checkpoint B1 runs, no adapter). Refused otherwise."""
    names = sorted(n for n, c in (contracts or {}).items() if n in (registry or {}) and TASK in _tasks(c))
    if len(names) != 1:
        raise StepRefused("exactly one registered agent declares the task %s (found %d)" % (TASK, len(names)))
    if _tasks(contracts[names[0]])[TASK].get("form") != FORM:
        raise StepRefused("the task %s is declared in the %s form" % (TASK, FORM))
    return names[0]


def rules_of(convention_registry):
    """[(registry id, rule id the findings carry, rule text)] in registry order: the operator's own id
    (finding_record.source_rule_id_for) where the heading carries one, else the registry id."""
    import finding_record
    out = []
    for c in (convention_registry or {}).get("conventions") or []:
        if not isinstance(c, dict) or not c.get("id"):
            continue
        rid = finding_record.source_rule_id_for(c["id"], convention_registry) or str(c["id"])
        out.append((str(c["id"]), rid, str(c.get("rule") or "")))
    return out


def duplicate_rule_ids(rules):
    """The rule ids (case folded, as the gate matches them) two or more rules carry: the gate cannot tell their
    findings apart, so none of them is gated or asked."""
    seen, dup = {}, set()
    for _cid, rid, _text in rules:
        key = rid.casefold()
        if key in seen:
            dup.add(key)
        seen[key] = rid
    return dup


def unit_of(document_text, document_id, quote):
    """The unit whose text holds the bare answer's quote (whitespace-normalised), through the pipeline's own unit
    split (`paired_review.unit_texts_for`); None when it is held by none or by more than one."""
    import paired_review
    wanted = " ".join(str(quote or "").split())
    if not wanted:
        return None
    hits = [u["unit_id"] for u in paired_review.unit_texts_for(document_text, document_id).values()
            if wanted in " ".join(str(u.get("text") or "").split())]
    return hits[0] if len(hits) == 1 else None


def _doc_judge():
    import doc_judge
    return doc_judge


def _item(doc_id, rule_id):
    return "%s::%s" % (doc_id, rule_id)


def run(run_dir, op_docs, convention_registry, ask_for, *, system_path=None, prompt_config=None, on_bare=None,
        backend=None, display=None):
    """Gate, then one bare call per unresolved (document, rule). `ask_for(doc, rule_id, rule_text)` returns
    (ask, call_of, seen): `ask(user)` makes the one call and returns the reply text (None for a failed call),
    `call_of[user]` is its reply record id, and `seen` what the call reported: its backend and model, the SHA-256 of
    the question as sent (after masking, `question_sha256_sent`) and the backend's model identity (`identity`, for
    the adapter state). `on_bare(call_id)` marks the reply not promoted. `backend` is the call's backend: a backend
    that is not local makes no call (rule 1: no cloud model in a Shimmer system). A document id that is not a plain
    file name, and a rule id two rules carry, are recorded refused, never gated or asked. `display`, when given, is
    filled with {document id: [what the reviewed document shows for each unresolved rule]}: the bare answer's
    outcome, quote and reason as the model wrote them, and the unit its quote stands in (model text, so it is never
    written into quote_gate.json). Writes <run_dir>/audit/quote_gate.json and returns it."""
    run_dir = Path(run_dir)
    qr = shimmer_system.composing_rule(system_path)
    dj = _doc_judge()
    config = dj.load_config(prompt_config) if prompt_config is not None else dj.load_config()
    rules = rules_of(convention_registry)
    duplicates = duplicate_rule_ids(rules)
    docs = {str(d["id"]): d for d in op_docs or []}
    plain = {doc_id for doc_id in docs if plain_file_name(doc_id)}
    gated_rules = [(cid, rid, text) for cid, rid, text in rules if rid.casefold() not in duplicates]
    table = {_item(doc_id, rid): (doc_id, rid) for doc_id in sorted(plain) for _cid, rid, _t in gated_rules}
    runs = {doc_id: run_dir for doc_id in plain}
    texts = {doc_id: str(d.get("text") or "") for doc_id, d in docs.items()}
    rule_text = {rid: text for _cid, rid, text in gated_rules}
    rows = []
    counts = {"rules": 0, RESOLVED: 0, UNRESOLVED: 0, REFUSED: 0, "bare_calls": 0, "bare_failed": 0,
              "bare_not_local": 0}
    local = backend is None or backend in LOCAL_BACKENDS
    for doc_id in sorted(docs):
        for _cid, rid, _text in rules:
            why = (NOT_A_FILE_NAME if doc_id not in plain else
                   DUPLICATE_RULE_ID if rid.casefold() in duplicates else None)
            if why is not None:
                rows.append({"document_id": doc_id, "rule_id": rid, "state": REFUSED, "reason": why})
                counts["rules"] += 1
                counts[REFUSED] += 1
    # The document text the run read, as quote_read reads a run's text (<dir>/<document id>.md); the folder is the
    # run's own, and only the files written here are removed after, one by one, then the emptied folder.
    run_dir.mkdir(parents=True, exist_ok=True)
    text_dir = tempfile.mkdtemp(prefix="quote_gate_text_", dir=str(run_dir))
    written = []
    try:
        for doc_id in sorted(plain):
            target = Path(text_dir) / (doc_id + ".md")
            target.write_text(texts[doc_id], encoding="utf-8")
            written.append(target)
        detail, _seen = shimmer_system.gate(table, runs, text_dir, system_path)
        cache = {}
        for key in sorted(table):
            doc_id, rid = table[key]
            if doc_id not in cache:
                cache[doc_id] = (qr.run_records(run_dir, doc_id), qr.norm(qr.document_text(run_dir, doc_id, text_dir)))
            recs, normed = cache[doc_id]
            found = qr.item_findings(recs, rid)
            passing = sum(1 for f in found if qr.finding_passes(f, normed))
            resolved = qr.is_pass(detail[key])
            row = {"document_id": doc_id, "rule_id": rid, "findings": len(found), "passing_findings": passing,
                   "gate": detail[key], "state": RESOLVED if resolved else UNRESOLVED}
            counts["rules"] += 1
            counts[row["state"]] += 1
            if resolved:
                row["shown"] = CHECKED_MARK
                rows.append(row)
                continue
            row.update(shown=BARE_MARK, bare=None)
            if not local:
                counts["bare_not_local"] += 1
                row["bare"] = {"made": False, "reason": "backend %s is not local" % backend}
                rows.append(row)
                continue
            ask, call_of, seen = ask_for(docs[doc_id], rid, rule_text[rid])
            user = dj.render_user(config, document=texts[doc_id], rule_text=rule_text[rid])
            reply = ask(user)
            call_id = call_of.get(user)
            counts["bare_calls"] += 1
            bare = {"made": True, "reply_record": call_id, "promoted": False, "outcome": None, "class": None,
                    "kept": False, "refusal": None, "question_sha256_sent": seen.get("question_sha256_sent"),
                    "backend": seen.get("backend"), "model": seen.get("model"),
                    "adapter": adapter_state(seen.get("identity"))}
            parsed = None
            if reply is None:
                counts["bare_failed"] += 1
                bare["refusal"] = "no_reply"
            else:
                parsed = dj.parse_reply(reply, config)
                kept, refusal = dj.screen(parsed, texts[doc_id], config)
                bare.update(outcome=parsed["outcome"], kept=bool(kept), refusal=refusal,
                            **{"class": dj.outcome_class(config, parsed["outcome"]) if kept else None})
            if on_bare is not None and call_id:
                on_bare(call_id)
            row["bare"] = bare
            rows.append(row)
            if display is not None:
                quote = (parsed or {}).get("quote") if bare["kept"] else None
                display.setdefault(doc_id, []).append({
                    "rule_id": rid, "reply_record": call_id, "outcome": bare["outcome"], "kept": bare["kept"],
                    "refusal": bare["refusal"], "quote": quote, "reason": (parsed or {}).get("reason"),
                    "unit_id": unit_of(texts[doc_id], doc_id, quote) if quote else None})
    finally:
        for target in written:
            if target.is_file() and not target.is_symlink():
                target.unlink()
        try:
            Path(text_dir).rmdir()      # only when empty: nothing else is ever removed
        except OSError:
            pass
    record = {"schema": SCHEMA, "system": shimmer_system.record(system_path), "task": TASK,
              "marks": {RESOLVED: CHECKED_MARK, UNRESOLVED: BARE_MARK}, "counts": counts, "rows": rows}
    path = run_dir / "audit" / RECORD_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def summary_line(record):
    """The one run summary line: the system and its counts."""
    c = record["counts"]
    return ("%s, in-run step: %d rules resolved, %d unresolved, %d bare calls, %d refused (%s)"
            % (record["system"]["name"], c[RESOLVED], c[UNRESOLVED], c["bare_calls"], c[REFUSED], BARE_MARK))
