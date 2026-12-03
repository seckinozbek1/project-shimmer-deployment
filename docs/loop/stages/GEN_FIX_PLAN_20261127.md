# Fix plan after the OLMo smoke miss (27 November 2026, Fable, planning only; D-1009, D-1010)

Proposed by Fable (read-only). Applied only after two blind Opus agents approve it. Everything here is unpaid, on branch wed/gen-api-fix, with a rented check before merge.

## 1. The fix

### 1.1 Validator mask (tools/neg_synth.py reply_problems)
Line 844 tests the whole `out` list, so one empty title masks the cross-field checks of every article. The mask dates from f6027832, so single mode has it too. Change: collect each article's own text codes in a local list, and skip the cross-field block only for a slot whose own wording or revision is empty. Gate the change on `call_mode == "small_calls"`, as `option_mark_of` already does: single mode stays byte-identical (checks 736 and 749 and tools/neg_synth_gen_old_verdicts.json bind its code lists to aa6a4d6c). Proof: a fixture with an empty title, an empty slot in article 1 and a bad share in article 2; small mode reports revision_share on article 2, single mode's list is unchanged; neutralised by restoring the global test. The new pre-registration states that the new first-pass figure is not comparable to 0.8692.

### 1.2 Revision rule: a separate revision call (option b)
Reason: the measure is arithmetic and models count words badly; a prompt-only "two thirds" sits at 0.64 at 40 words against the 0.70 ceiling. Fable's hand count also puts the worked examples out of band (0.71, 0.73, 0.83, because a comma on the last kept word breaks a gram), so a prompt-only change keeps teaching the wrong thing. Design in tools/neg_synth_small.py:
- the article call asks only for the lead-in and the wordings;
- per slot, Python takes the first k words of the wording, k = 4 + round(mid x (N - 4)), mid read from revision_share_band;
- the model writes a REVISION that starts with that stretch verbatim and ends differently; Python checks the prefix, and a miss is a failed field;
- a new retry unit "revision" asks again for that revision only (no wording rewrite, no statement refresh).
config/neg_synth_small_calls.json: a `revision` template and example, retry_reasons.revision_share updated, REVISION lines dropped from the article example. Proofs: every worked example passes the cross-field checks; a fake model echoing the prefix plus new words lands in band at N = 10, 20 and 40; `_article_parts` no longer misaligns pairs.

### 1.3 Family guard (check_generator)
config/neg_synth.json gets `generation.api_generator`: active false, decision id, family "claude", call_mode small_calls, `annotator_models` (empty), a pointer to the cloud reference alias in config/agent_registry.json. A new explicit argument mode="api" (default None leaves today's path untouched). Under it the guard refuses unless: the block is active; the family equals the block's family and the id contains it; the id is not dated; the id is not the cloud reference; the id is not in annotator_models, and that list holds two names (fails closed). Qwen, Phi and GPT stay refused in every mode. Proofs: each refusal; the default path unchanged for an OLMo id and for a Claude id.

### 1.4 API callable (new tools/neg_synth_api.py)
Not a rented-bound file. `generate(prompt, seed=None, max_new_tokens=None)` returns {"reply", "new_tokens"}. Inside that one function: the key through agent_wrapper.candidate_config_paths (its source name recorded, never its value); the alias resolved by model_registry.resolve_model_id against the live list; one reply_records.write per call (REPLIES-A); cost by cost_tracker from config/pricing.json. A small engine gives a chars/4 count so the allowance and at-allowance logic apply; no prefill. Proofs on a mocked client: N calls give N records, the key never appears in any output, a dated id is refused.

### 1.5 Overlap and word bands
No rule change. The separate revision call removes the revision-driven overlap and lets Python state the revision's word room; the rest is left to the stronger model.

## 2. Where the paid step can run
- Rented machine: not possible; the key would leave the laptop (BACKUP-NEVER-LAPSE-A).
- Proposal: the laptop, as a paid API step in the cloud-reference pattern (an intent line with its cap, a close line, a key_source): about 200 HTTP calls, no GPU, not a Shimmer pipeline run.
- Coded dependency: tools/loop/standing_orders_check.py check_api_key requires every paid close line to name a FOR_SECKIN heading holding exactly one "Seckin: evet (...)" line; without it order 2 fails and the guard refuses every later Lambda launch and seal. No agent writes that line for him, and skipping the spend store would leave the spend uncounted. So this one line needs the operator.
- Drawback in one sentence for the operator: the generation runs on your laptop with your key for some minutes, which bends the letter of the no-runs-here rule, and it cannot start until you write one evet line.

## 3. Annotators and money
- No record names the two annotators' models (BETA_PREREG.md says only "two different Claude models each"). The pre-registration names both in advance, they are copied into annotator_models, and every label record carries its model id. Suggested split, the operator's choice: generator Sonnet, annotators Opus and Haiku.
- Money, by code: API spend is not inside the 510 cap (loop_budget_guard.check: "nothing is added to Lambda's"); it has its own ceiling line in the spend store, and with no ceiling line every paid run is refused. The guard's docstring and docs/CLAUDE_REFERENCE.md lines 289 to 290 (D-401) are stale, superseded by D-453. D-1002 says inside the cap: apply both (fit the API ceiling, and also subtract the spend from the 510 line in DECISIONS).

## Not checked by Fable
Nothing was run; the example shares are hand counts. The spend store, FOR_SECKIN and docs/loop/private were not read (the API ceiling's room is unknown). D-735 not read. Where earlier paid API runs ran (cloud_reference_b1.py is not in the main checkout). Whether current Claude models accept the calls as designed. Live prices. Whether old_verdicts would in fact change without the gate.


## Approval (D-1011, 27 November 2026, two blind Opus agents): APPROVE WITH CHANGES; the union of both change lists is binding

Neither agent found a weakened guard or a pre-registered measure changed after its results, provided the points below hold.

1.1 validator
- Prove that the measure pass reads call_mode small_calls (validator_cfg in tools/neg_synth_gen.py around line 497); if it fell back to "single", the fix would do nothing in the measure.
- The new pre-registration says small mode now makes more retries (_retry_units reads the unmasked list), and that the new first-pass figure is not comparable to 0.8692.
- The smoke's verdict and figures are never recomputed under the new code (stated in the pre-registration and in DECISIONS).

1.2 revision call
- unit_of (tools/neg_synth_small.py around lines 381 to 386) sends revision_share, words:revision and revision to the new "revision" unit, not "slot".
- When a wording is retried (slot retry), its revision is asked again from the new Python prefix; the slot retry no longer asks for a REVISION line.
- The prefix check compares the first k words after sna.norm_text with the same tokens sna.grams uses (punctuation kept: "sends," is not "sends"), and requires word k+1 to differ.
- The pre-registration says the field count and the meaning of measure 1 change.

1.3 family guard
- mode="api" is passed through every caller of check_generator: provenance_row, the CLI (around line 1399) and tools/neg_synth_family_checks.py (around line 43), or API items are refused at provenance.
- Model choice stays in config/agent_registry.json (hard rule): the generator alias, the cloud reference and the annotators are named by registry entries, and neg_synth.json only points at them. No second owner of model choice.
- The annotator list fails closed, and its length is not fixed at two: BETA_PREREG.md says "two rounds, two different Claude models each", which may be up to four models.
- The labeller side: families_never_labeller (config/neg_synth.json around line 88) includes "claude"; it is left as it is unless the operator's D-1003 parking of the OLMo annotator needs a change, and the labeller text (around lines 81 to 100), BETA_PREREG.md section 5 (around line 42) and the NEG-SYNTH-A line in CLAUDE.md and docs/CLAUDE_REFERENCE.md are updated where they name OLMo as the generator.
- The guard checks the chosen split, so a generator alias equal to the cloud reference or to any annotator is refused; the cloud reference model is confirmed from its record before the pre-registration.

1.4 API callable
- reply_records.write needs a run_context: the plan names it and where the records land.
- No seed is sent to the API, and the record says so.
- The spend store's intent and close lines carry key_source, run_id and seckin_approved (the fields check_api_key reads).

2 and 3
- The D-1002 conditions are carried into the pre-registration: priced first; the Batch API used only where it fits (small calls depend on each other, so likely not, with the reason stated); each step under 5 USD; the Platform monthly limit (about 90 USD left until 1 December) and the money floor; the API ceiling in the spend store, and the spend also subtracted from the 510 line in DECISIONS.
- The paid step waits for one "Seckin: evet (...)" line under a named FOR_SECKIN heading; no agent writes it.


## Implementation notes (branch wed/gen-api-fix, written 2026-11-27 03:45 +03:00; unpaid, nothing run but fixtures)

What was built, by section (proofs in tools/neg_synth_gen_checks.py, gate checks one number higher):
- 1.1: `neg_synth._masked_slots`; small mode masks only a slot whose own wording or revision is empty; single mode keeps the whole-reply mask byte for byte (proofs 736 and 749 and tools/neg_synth_gen_old_verdicts.json unchanged and passing). The measure pass reads call_mode small_calls: `neg_synth_gen_pass.validator_cfg_from_file` sets it and the read record carries it (proof 766, check 767).
- 1.2: the article call asks for the lead-in and the wordings only; `neg_synth_small.revision_start` takes k = 4 + round(mid x (N - 4)) over the scorer's own tokens; `start_kept` checks the start (punctuation kept, word k+1 different), a miss is the failed field `revision_start`; `unit_of` sends revision_share, words:revision and every revision:* code to the "revision" unit; a slot retry asks the wording only and then the revision again from the new start (reason `wording_changed`), counted against that revision's one retry (proof 767, check 768).
- 1.3: `generation.api_generator` in config/neg_synth.json (active false) points at three roles in config/agent_registry.json `tool_roles`: NEG_SYNTH_API_GENERATOR (alias claude-sonnet-4-6, active false, the plan's suggested split, the operator's choice), NEG_SYNTH_ANNOTATORS (empty, so the guard fails closed; two to four distinct models) and NEG_SYNTH_CLOUD_REFERENCE (the agent LEGAL_ANALYST, cloud_reference.SEAT_AGENT). `tool_roles` is a new top-level table beside `agents`, so check 03's nineteen agents and every agent loop are untouched. `check_generator(..., mode="api")` is passed through `provenance_row(mode=...)` and `assemble --generator-mode api` (proof 768, check 769; check 710 also shows the shipped block refused).
- 1.4: tools/neg_synth_api.py (`ApiGenerator`, `CharEngine`, the spend lines). run_context: `neg_synth_api.RunContext(run_dir, run_id)`, run_dir the paid runner's own run folder outside the tracked tree; the records land in `<run_dir>/audit/model_replies` (reply_records.folder), agent NEG_SYNTH_API_GENERATOR, phase neg_synth_api, doc id the item id. No seed is sent and no prefill; the record says both. Intent and close lines carry run_id, key_source and seckin_approved {"heading"} (proof 769, check 770, mocked client only).
- After the two code reviews (Opus, Sonnet), written 2026-11-27: the client is built by cloud_reference.make_client (ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN and ANTHROPIC_BASE_URL cleared, the fixed base URL, no token, no retry); a deprecated model stops the step by the cloud reference's record scan (models.retrieve) and the required deprecations-page reading ("<url>, <YYYY-MM-DD>, not deprecated", checked before the key is read), beside the live list; every reply record and call names the alias, the live id and the served id (reply.model); annotator entries must be two to four distinct non-empty strings of the family, not dated (fails closed); an annotator may be the cloud reference's model (D-1002 forbids that only for the generator; a stated Claude-family limitation), and a provenance row written in api mode records it as `annotator_is_cloud_reference` (neg_synth.annotator_is_reference) so the pre-registration can state it; the generator still may be neither the cloud reference nor any annotator; in small mode an overlap of the revision's tail alone with the lead-in is the revision's code (revision_overlap_chapeau), routed to the revision unit; a revision unit whose wording gives no Python start goes to its slot (reason no_start) without spending the revision's retry; within a round the titles, chapeaux, slots and statements are asked before the revisions.
- Call count rule of a revision: one first call (none when its wording gives no start), then at most retries_per_field retry calls in all, whether its own unit asks it or a slot retry of its wording does; a slot asked in a round drops that round's revision unit, so a revision gets at most one call per round, and a slot retry with no revision retry left leaves the revision empty (failed field `revision_no_retry_left`) instead of calling.
- Not done: no runner or CLI for the paid step yet (it needs the pre-registration and the operator's evet first); `active` stays false in both files.

Points the new pre-registration must carry (from the binding list above, none written yet):
- small mode now makes more retries (_retry_units reads the unmasked list) and the new field-level first-pass figure is not comparable to 0.8692;
- the field count and the meaning of measure 1 change: a revision is now its own call and revision_share names the revision field alone (before: both fields of the slot); a missing wording in an article answer now fails every slot of that article (no REVISION line is left to anchor it);
- the smoke's verdict and figures (D-1009) are never recomputed under the new code (also to be stated in DECISIONS);
- the generator alias, the two to four annotators and the cloud reference model, named in the registry before it and confirmed from the cloud reference's record;
- the D-1002 conditions of section "2 and 3" above.

Found while building (where the plan or the task text was off):
- docs/loop/stages/BETA_PREREG.md was NOT given the dated note: its LF SHA-256 is bound into every build-pass prompts file (`prereg_sha256`) and so into proof 736's golden file digest; any appended byte breaks the single-mode identity check, which may not be weakened. The note belongs in the new pre-registration instead.
- benchmark/baselines/cloud_reference_b1.py does exist on this branch (section "Not checked by Fable" said it is not in the main checkout).
- tools/loop_budget_guard.py's `check` docstring still says the cloud reference's API spend "counts with Lambda's (D-401)"; the code does not (D-S121, D-453). It is a bound guard file, so it is left for a re-seal batch; docs/CLAUDE_REFERENCE.md is corrected.
