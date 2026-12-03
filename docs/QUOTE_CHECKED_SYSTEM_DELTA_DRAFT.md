# Quote-checked system inside one product run: DELTA draft for the operator (2 December 2026)

> **Appended as INFRA-059 on 2 December 2026 18:00 +0300 (commit 25bf3eb5, D-1192, D-1218), text below unchanged
> apart from the filled placeholders (Seckin 17:53, G-20261202-1754).** The in-run step still ships off
> (`in_run_step` absent); measurements keep the phase A composition until the equality count is reported. The
> paragraph below records the state before the append.

DRAFTED, NOT RATIFIED, NOT APPENDED. No agent applies it. It enters `config/constitution.json` only through
`scripts/constitution_guard.py` on the verified no-gap path (INFRA-029 tripwire, INFRA-043
`verify_amendment_append`), one amendment in one write, after the operator's own line, with his words and time
written into `approval`. This file changes nothing; `config/constitution.json` is not touched by it.

Sources: D-1150 (Seckin, 2 December 2026 11:56, G-20261202-1157: the quote-checked system is Shimmer from now
on; plain Shimmer kept only as a frozen baseline); D-1152 (the lead, 12:05: phase A now, phase B by a ratified
DELTA and a re-seal); the plan `docs/loop/stages/drafts/QUOTE_CHECKED_DEFAULT_PLAN_20261202.md` sections 2, 4
and 7; phase A as built (QUOTE-CHECKED-A, `config/shimmer_system.json`, `scripts/shimmer_system.py`, checks 818
to 821).

## Why phase B needs a DELTA and phase A does not

Phase A composes two arms after they ran, in the harness and the reader: the pipeline (B3) and the bare open
model's doc_judge pass (B1). No product run changes and no model step is added, so no governed structure is
touched. Phase B puts the same rule inside one product run: after the review phase, Python runs the quote gate
per (document, rule), and for every rule with no passing finding (an "unresolved" rule) one call of the same open
model is made, and its outcome is shown as the bare model's. That is a new model step in the governed
inter-agent structure (a new task of a registered agent, a new run record, a new mark on what an operator sees),
so it needs an operator-ratified, append-only amendment. D-1150 is a decision, not an appended amendment.

## The id

The lead tip's `config/constitution.json` holds amendments up to INFRA-058 (the ontology relations measurement,
D-1096). This draft carries **INFRA-059**. The guard allows only `prior_max + 1`: if any branch appends INFRA-059
first, this id moves to the next free one at the time of the append, and the text is otherwise unchanged.

## The amendment, exactly as it would be appended

The values in angle brackets are filled at the append from the operator's own answer and the decision that
records it; nothing else changes.

```json
{
  "id": "INFRA-059",
  "created": "<the append date, YYYY-MM-DD>",
  "kind": "system_composition",
  "title": "Shimmer is the quote-checked system inside one product run: after review, a Python quote gate per (document, rule) and, for each rule with no passing finding, one call of the registered JUDGE agent on the same open model, shown marked as the bare model's outcome; behind the one key system of config/shimmer_system.json",
  "genesis_part": "VII",
  "operator_approved": true,
  "approval": {
    "date": "<the date of his answer>",
    "by": "operator",
    "words": "<his line, verbatim, with its time>",
    "asked": "The lead's question of <date> (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md): append the in-run form of the quote-checked system D-1150 made Shimmer, so that one product run, not a composition of two runs, is the system.",
    "channel": "<chat or SUPERVISOR_INBOX, with date and time +0300, and who relayed it>",
    "authorization": {
      "date": "<the date of his answer>",
      "by": "operator",
      "words": "<his line, verbatim>",
      "recorded_in": "docs/loop/DECISIONS.md D-1150 (the system), D-1152 (phase A and B) and <the decision id recording this append>",
      "what": "the loop appends this one amendment through scripts/constitution_guard.py on the verified no-gap path; the in-run step, its run record and its checks are built and landed before the append behind the key, refused at boot without this amendment, and every bundle sealed after the landing is re-sealed (CONTROLLER-BINDING)"
    }
  },
  "change": {
    "key": "config/shimmer_system.json (schema shimmer-system-v1), read at call time by scripts/shimmer_system.py, is the one key. system quote_checked runs the in-run step; system frozen_baseline names plain Shimmer at commit e9cccd28 (tag v1.0-beta-freeze-2) for reproducing recorded figures only and runs no in-run step. An unreadable file, an undeclared value, an unknown key, a rule source whose bytes differ from the declared SHA-256, or quote_checked's in-run step without this amendment stops the run at boot with exit 9 before any model call. No agent writes the key.",
    "gate": "After the review phase and before amendments are rendered, Python runs the quote gate per (document, rule) over the run's typed records on the bus, with the code of benchmark/baselines/quote_read.py (finding_passes, quote_gate_detail) and no second copy: a finding of the rule passes when it carries quote or quote_b (quote_b of a claim_not_met finding is not read) and every field it carries has at least 12 characters and 2 tokens after Unicode NFC and whitespace collapse only and is found verbatim in the document text the run read. A rule with at least one passing finding is resolved; any other rule is unresolved. No model takes part in the gate.",
    "bare_step": "For each unresolved (document, rule), one call of the registered JUDGE agent under a declared task in its contract (JUDGE-AGENT-A): the doc_judge question of DOCJUDGE-A for that document and rule, on the same open model, with no adapter and no candidate change, decoded under the frozen evaluation policy read at call time (DECODING-A), its reply written as exactly one reply record inside its backend function (REPLIES-A). Resolved rules make no call. Under the local profile the call reaches no web (NO-WEB-LOCAL-A). No cloud model takes part (rule 1 of docs/loop/RULES_20261201.md).",
    "outcome": "Per (document, rule): a resolved rule shows Shimmer's findings marked quote checked; an unresolved rule shows the bare judge's outcome marked as the bare model's answer, model-written and not checked by Python (HONEST-OUTPUT-A), and Shimmer's unpassed findings stay visible and marked, never removed. The bare outcome is never promoted to an amendment; amendments are rendered from typed, computed Finding records as before.",
    "record": "The run writes audit/quote_gate.json (per document and rule: findings, passing findings, resolved or unresolved, the bare call's reply record id where one was made) and one line in the run summary naming the system and the counts of resolved rules, unresolved rules and bare calls. No new field in the per-item envelope (INFRA-037 unchanged).",
    "equality": "Before the in-run step replaces the harness composition in any measurement, the equality of its bare outcomes with the recorded B1 answers of the same development items is measured and reported as a count (identical n of N); until then measurements keep the phase A composition.",
    "unchanged": "The review phase, every agent's other tasks, every contract except the one declared JUDGE task, the verifiability gate, the relation rules, the amendment renderer and the sensitivity boundary are unchanged. LAW-IV, INFRA-029 and INFRA-041 apply unchanged.",
    "scope": "Extends governed inter-agent structure by append only: one declared JUDGE task, one post-review step and one run record, behind one key. No seed law, existing amendment, agent, relation or verdict is modified."
  },
  "reason": "D-1150 (Seckin, 2 December 2026 11:56): the quote-checked system is Shimmer from now on, plain Shimmer kept only as a frozen baseline. Phase A (D-1152) composes the pipeline and the bare model after two runs; one product run is still the pipeline part only. Putting the rule inside one run adds a model step to a product run, which is governed structure.",
  "note": "Append-only DELTA (allowed by the INFRA-029 amendment tripwire, verified by the INFRA-043 no-gap path; no seed law or existing amendment modified or deleted). Drafted in docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md. The in-run step changes scripts/pipeline.py: the pinned function hashes of benchmark/fixtures/topology_reference_contract.json and multi_round_baseline_contract.json that it touches are recorded as reference amendments, and every sealed bundle is re-sealed (CONTROLLER-BINDING). The selection was made on the NEWPOOLS test sets after their results were seen; confirmatory evidence must come from items not yet used. On those sets the system is at the bare model's level, not shown above it, and part of its answers are the bare model's."
}
```

## Plain English summary

Today Shimmer (quote-checked) is put together after two separate runs on the same items: the review pipeline
and the bare open model. This amendment would let one review run do it by itself. After the review, Python
checks, rule by rule, whether at least one finding quotes the document word for word. Where none does, the same
open model is asked once, the plain question about that rule, and its answer is shown marked as the bare model's
answer, beside Shimmer's unchecked findings, which stay visible. Nothing a model writes becomes an amendment.

## What has to exist before the append

1. The declared JUDGE task in `config/agent_contracts.json` and its harness entry (generated, check 260).
2. The post-review step in `scripts/pipeline.py` calling `scripts/shimmer_system.py` (the gate through
   quote_read's own code), `audit/quote_gate.json` and the summary line; refused at boot without this amendment.
3. Gate checks with neutralise, fail, restore, pass: the step runs only under quote_checked with the amendment;
   resolved rules make no call; each unresolved rule makes exactly one call with one reply record; the bare
   outcome is marked and never promoted; frozen_baseline runs no step.
4. Reference amendments for every pinned pipeline function the step changes, and the equality count against
   recorded B1 answers on saved development items.
5. A re-seal of every bundle after the landing; README, docs/RUNTIME_REFERENCE.md, CLAUDE.md and
   docs/CLAUDE_REFERENCE.md#quote-checked-a then say "bare-model step: in this run".
