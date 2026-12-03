# Design note: marking the last ask in a replay (27 November 2026)

Design only. No code, no switch change, no run (D-1038 item 2). It goes to two blind Opus agents before any code.

## The gap

`semantic_waves.changed_input_retry` sets `clone._last_ask = True` on each single-span re-ask (scripts/semantic_waves.py near line 396). `contract_decoding.for_call` reads it through `withholds_refusal(wrapper, spec)` and builds the grammar without the refusal object. `contract_decoding.for_prompt`, which the replay pass uses (benchmark/baselines/replay_prompts.py `ReplayBackend.generate`, also hf_aux_child.py and vllm_constraint.py), takes only the rendered prompt and builds `Constraint(..., 'rendered_prompt')` with no `withhold_refusal`. It has no wrapper and the rendered prompt carries no marker (the prompt bytes are pinned, EXTRACTION-A). So a replay arm under "withheld" decodes exactly as "admitted" and measures nothing new.

## Bound files it touches

- scripts/contract_decoding.py: `for_prompt` gains a `last_ask=False` parameter passed to `Constraint(withhold_refusal=withholds_refusal_spec(spec, last_ask))`. Runtime file.
- benchmark/baselines/replay_prompts.py: the prompt row carries the mark, `load_prompts`/`extract` read it, `generate` passes it. Also the two pass-through callers (hf_aux_child.py, vllm_constraint.py) for the same parameter.
- scripts/verify_session1.py and a new check (renumbered at merge).
- Not touched: tools/ordinary_final_cloud.py, tools/ordinary_final_run.py, tools/ordinary_final_bound_cloud.py, the other CONTROL_FILES (tools/prepare_ordinary_final_run.py CONTROL_FILES). The replay declaration digest (prepare_ordinary_final_run, from replay_prompts.json) changes for a file carrying the mark.

## Does it force a re-seal (CONTROLLER-BINDING)?

CONTROLLER-BINDING pins the controller source hashes of the seven or more `local_control_hashes` files; a change to one of them refuses every earlier bundle. The files above are not in that list, so no already-sealed bundle is refused for this change alone, provided none of the CONTROL_FILES is edited. But the bundles that run the arm carry scripts/ and benchmark/baselines/ in their own archive, so the arm needs a new seal and the sealed replay file's digest differs. Any earlier sealed replay bundle stays valid for the old behaviour. Caveat to verify before code: whether the sealer's runtime hash set includes contract_decoding.py (a change there would also change every new bundle's runtime hash); and D-1038 records that a replay-path change made sealed bundles refuse once before, so the first step is a read-only trace of what the seal binds.

## Option 1: a mark on the prompt row, outside the prompt bytes

`extract` writes `last_ask: true` on a row only when the source reply record says it was a changed-input retry ask (generation_observation `changed_input_retry_call` with that call_id). The prompt text, its SHA-256 and the pair rows are unchanged; `generate` passes `last_ask=row.get("last_ask", False)`.
- Risks: needs the source evidence to carry the retry event (it does for the four tables, call ids match); a hand-edited file could mark a first ask (a check refuses a mark on a row whose source call is not a retry call); the row schema changes, so older files must still load with default False; DEV rows have no source retry, so they stay unmarked and DEV would read as unchanged by construction, which is the point of D-1036 measure 4 but gives no information on withheld.

## Option 2: a pass-level mode that withholds on single-span prompts

A replay option `last_ask_mode: single_span` treats every replayed prompt with exactly one owned alias as a last ask. No row change.
- Risks: a first ask can also own one span (a one-span document), so the mode would intervene on first asks and break D-1036 measure 3 (0 interventions on replies valid at their first ask) by definition; it needs a new option in the replay declaration, which tools/ordinary_final_run.py validates (REPLAY options, a CONTROL_FILE), so it can force a full re-seal of every bundle. Not preferred.

## Recommendation for the reviewers

Option 1, because it keeps the prompt bytes and the controller untouched and marks only what Python recorded. Neither option is built until two blind Opus agents have read this note and the pre-registration draft, and neither flips the shipped "admitted".

## Open questions for the reviewers

- Does the sealer pin scripts/contract_decoding.py in a runtime hash set beyond the archive?
- Should the table arm skip the replay path altogether and run the pipeline (where the mark already exists), leaving the replay mode for DEV and LEGAL_ANALYST rows only (which carry no last ask)?
