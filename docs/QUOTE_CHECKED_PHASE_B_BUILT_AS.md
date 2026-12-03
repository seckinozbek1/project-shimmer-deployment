# Quote-checked system, phase B: built-as notes and the text that follows the append (2 December 2026)

This file is written beside docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md, which stays as approved (D-1192). It does
not change the amendment. Part 1 says how each clause of the amendment's `change` is built on branch
phaseb/inrun, so the lead can check the wording before the append. Part 2 is the proposed wording change to
"equality". Part 3 holds the text that goes into the docs once the amendment is appended and the step is
switched on. Part 3 is marked AFTER THE APPEND and is not live yet.

## 1. Built as

- key: `config/shimmer_system.json` is unchanged as shipped. quote_checked may carry one optional key,
  `in_run_step` (`off` or `on`). If it is absent, the step is off. Any other value is refused with exit 9.
  `scripts/shimmer_system.py` stays the one reader (`in_run_step`, `in_run_ratified`, `in_run_decision`).
  `pipeline.main` makes the decision once at start (`_quote_checked_startup_guard`), right after the
  INST_FINDER guard. A refused declaration, or `on` with no ratifying amendment, prints one line and returns 9
  before any wrapper or model call (check 831 runs `pipeline.main` itself). frozen_baseline runs no step. The
  amendment is found by its content, never by its id. Only amendments with `operator_approved` exactly true
  whose `change` names `config/shimmer_system.json` are read, and the last of them decides, so a later revoking
  amendment turns the step off. It ratifies only when it is of kind `system_composition` and its `change`
  names `config/shimmer_system.json`, `quote_checked`, `doc_judge` and `audit/quote_gate.json`. A title, reason
  or note is never read. The draft's own JSON block meets all four (checks 825 and 832). With the step on, boot
  also refuses a missing or wrong-form `doc_judge` task and an unreadable question config (check 833).
- gate: `pipeline._quote_checked_step` runs after phase 5.5 and before phase 6, inside the
  convention-review branch. It calls `scripts/quote_checked_step.run`, which gets its labels from
  `shimmer_system.gate`, that is, quote_read's own `quote_gate_detail`. The finding counts beside each label
  come from quote_read's `run_records`, `item_findings`, `finding_passes` and `norm`, with no second copy.
  The document text the run read (each operational document's text) is written for the gate into a folder
  inside the run, as `<doc id>.md`. Each file is removed after, one at a time, and then the emptied folder.
  Rules are the run's conventions, keyed by the operator's id where the heading carries one, else by the
  registry id.
- bare_step: the call is one narrow call (`_narrow_ask`), which covers LAW-IV masking, the prompt and call
  evidence, and one reply record written inside the backend function. The agent is the one whose contract
  declares the new task `doc_judge` (JUDGE, reply form, no tools). The question is DOCJUDGE-A's G1 question
  (`doc_judge.render_user` over `doc_judge_prompt.json`, allowance 256), read by `parse_reply` and `screen`.
  The call runs on JUDGE's own registered model. That is B1's model: every B1 prompt of the D-1159 run and of
  BETA_CD_VAL is doc_judge.py form `b1`, on local_auditor, checkpoint base, the group model being the same
  model JUDGE's registry entry names, with no adapter. So there is no PROCESSOR route and adapter 168 does not
  arise. Check 834 resolves the real wrapper under the local profile, without loading the model, to the model
  of B1's groups in `doc_judge_prompt_j1.json`, base checkpoint, through the shared loader in base and final
  mode. A backend outside `decoding_policy.LOCAL_BACKENDS` makes no call (rule 1). Each row records the SHA-256
  of the question as sent, after masking (`question_sha256_sent`), the backend and model the call reported, and
  the adapter state the backend reported after the call (from `_model_identity`, not a constant). A document id
  that is not a plain file name and a rule id two rules carry are recorded refused, never gated or asked
  (check 835).
- outcome: a resolved rule is marked "quote checked". An unresolved rule's bare answer is marked "the bare
  model's answer: model-written, not checked by Python, never promoted", and its reply is recorded
  `not_promoted`. Nothing is posted to the bus, so Shimmer's unpassed findings stay as they were and no
  amendment can come from the bare answer. The reviewed document (READABLE-A) shows each unresolved rule's bare
  answer (outcome, quote, reason) at the unit its quote stands in, or with the findings that name no part. The
  model-finding mark sits on the same line, and the header carries a count. The rows travel on the document's
  pairing record (`quote_gate`, also written to `audit/pairing_map.json`). Shimmer's unpassed findings stay
  shown and marked. The desk serves the same file (check 836).
- record: `audit/quote_gate.json` (schema `quote-gate-v1`) holds the system record, the two marks, the counts
  (rules, resolved, unresolved, refused, bare_calls, bare_failed, bare_not_local) and one row per document and
  rule: findings, passing findings, the gate's label, the state, the mark, and for a bare call the reply record
  id, outcome, class, kept, refusal, the sent question's SHA-256, backend, model and adapter. It holds ids, counts and labels
  only, never a quote or a reply text. The summary line is `orch.run_flags["quote_checked"]`, which the run
  summary already carries. No envelope field changed (INFRA-037).
- equality: `tools/quote_checked_equality.py` takes quote_gate.json files, an item table
  `{item id: [document id, rule id]}` and recorded B1 classes `{item id: class}`. It prints
  "identical n of N" over classes, with resolved items, missing rows and missing B1 classes counted apart and
  both forms named. It was tested on fixtures only (check 830) and has not been run on any reply. Getting
  B1's recorded labels into classes is the reader's job (the adapters' mapping); this script reads no reply
  and no key.
- unchanged: the review phase, every other contract and task, the verifiability gate, the relation rules,
  the amendment renderer and the sensitivity boundary are untouched. The JUDGE contract gains the one task
  `doc_judge`. `config/agent_harness.json` was regenerated (check 260).
- pinned functions: reference amendments of 2 December 2026 in both
  benchmark/fixtures/topology_reference_contract.json and multi_round_baseline_contract.json: `main` changed,
  and `_quote_checked_startup_guard` and `_quote_checked_step` are new. A second amendment records the
  review fixes to the two new functions. The causal probe plan's freeze row for `scripts/pipeline.py` is
  re-pinned (check 823).
- re-seal: no controller file of the binding changed. The runtime a bundle carries did (scripts/pipeline.py,
  scripts/shimmer_system.py, scripts/quote_checked_step.py (new), scripts/reviewed_document.py, scripts/ui/localization_catalog.js, config/agent_contracts.json,
  config/agent_harness.json, scripts/build_agent_harness.py, scripts/verify_session1.py), so every bundle
  sealed before the landing is re-sealed. The step imports benchmark/baselines/doc_judge.py and quote_read.py
  at run time, so a bundle that runs the step must carry benchmark/baselines (phase A's rule source already
  requires quote_read.py).

## 2. Proposed wording (A) for change.equality (not applied; the draft is unchanged)

In "equality", replace "the equality of its bare outcomes with the recorded B1 answers of the same development
items is measured and reported as a count (identical n of N)" with "the agreement of its bare outcomes, read as
classes (FLAG, CLEAR, UNDECIDED), with the recorded B1 answers of the same development items, read as the same
classes, is measured and reported as a count (agreeing n of N), the two questions' forms named beside it".

Why: in a product run the in-run question can only be the G1 form (one user turn: holds, not met, cannot be
settled), because a product run has no benchmark label set. B1's recorded answers are the b1 form: a system
turn and a user turn per benchmark item, with that benchmark's labels and allowance 2048. The two can agree
only on classes, never byte for byte.

## 3. AFTER THE APPEND (apply once the amendment is in config/constitution.json and the lead switches the step on)

Switching it on: add `"in_run_step": "on"` to `systems.quote_checked` in config/shimmer_system.json (one key,
no other change), then re-seal. Check 825 then reads the shipped declaration as on. Its first case
("shipped boots with the step off") must be updated in the same commit to "shipped boots with the step on
under the appended amendment".

README.md, replace the sentence "For now the two parts run side by side and are combined after both ran: a
single review run from the launcher or the desk is the pipeline part only." with:

> One review run does all of it: after the review, Python checks each rule's findings for word-for-word quotes,
> and where none passes, the same open model is asked once, the plain question about that rule; its answer is
> shown marked as the bare model's, beside Shimmer's unchecked findings, and never becomes an amendment
> (bare-model step: in this run).

docs/RUNTIME_REFERENCE.md, replace "As shipped the step is off, so a single run from the launcher, the desk, the
wizard or `scripts/pipeline.py` is the pipeline part only." with:

> The step is on (INFRA-059 appended; bare-model step: in this run): a single run from the launcher, the desk,
> the wizard or `scripts/pipeline.py` is the quote-checked system, and `<run>/audit/quote_gate.json` names, per
> document and rule, whether Shimmer's findings or the bare model's answer stand.

CLAUDE.md, in QUOTE-CHECKED-A replace "composed by the harness after the two arms ran until the in-run step is
ratified" with "one product run is the system (bare-model step: in this run, INFRA-059)", and "is built behind
the optional key in_run_step, off as shipped," with "runs under in_run_step on,".

docs/CLAUDE_REFERENCE.md#quote-checked-a, replace the phase B bullet's first sentence "Phase B, built and
switched off (D-1192 approved the draft; the amendment is appended by the lead after the code lands)." with
"Phase B, in force (INFRA-059, D-1192; bare-model step: in this run)." Also change "which is the shipped
state, so a product run is exactly as in phase A" to "the shipped value is on". In the bullet "Until phase B,
the system is a composition made by the harness...", change "Until phase B" to "Before INFRA-059". The equality
clause stands as measured above until a figure from tools/quote_checked_equality.py is recorded. Until then,
measurements keep the phase A composition.
