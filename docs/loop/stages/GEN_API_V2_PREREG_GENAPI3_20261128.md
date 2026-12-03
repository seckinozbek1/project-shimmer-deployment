# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, the next 18 items, positions 7 to 24 (GEN_API3, 28 November 2026)

Status: DRAFT (28 Nov 2026), committed before the 6-item step's hand-back exists. The outcome of the 6-item step (GEN_API2) is not known at writing: no reply of it has been read, and nothing below depends on it. This file becomes FINAL only after the declared fill-ins (marked TO_FILL) are made and these conditions hold:
- a decision records the 18-item step: D-1073 (the build plan and its choices), with D-1068 (the order: probe, 6-item step, 18-item step), D-1071 and D-1072;
- the operator's own approval line for this run exists under the FOR_SECKIN.md heading opened at 15:01 on 28 Nov 2026 for the 18-item step with a cap of 20,00 dolar (heading text: TO_FILL). The lead writes no approval line;
- the GEN_API3 runner and lead steps have had two code reviews (Opus and Sonnet) of the diff against GEN_API2, every blocking finding is fixed, and the hashes below are those of the final bytes;
- the 6-item step (GEN_API2) has ended with its hand-back read and every D-1070 Q2 condition holds (Gate 0);
- the start files for GEN_API3 are written and checked by the lead before any start;
- this file is committed.

After the DRAFT commit, only the declared fill-ins change: the GEN_API3 file SHA-256 values, the 18-card digest and counts from select, the test totals, the 6-item outcome as counts only, and the approval heading text. Nothing in a target, the cap, the deadline, the latest start or the cards rule changes. Run values are not hashed.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_20261127.md (FINAL, 27 Nov, the record of GEN_API1) nor docs/loop/stages/GEN_API_V2_PREREG_GENAPI2_DRAFT_20261128.md (FINAL, the record of GEN_API2). Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model. GEN_API2's files are never edited; their LF hashes are recorded before the GEN_API3 copy is made and checked after it.

Decision ids: D-1011, D-1013, D-1021, D-1022 (as in the 27 Nov file), D-1046 to D-1052 (the GEN_API1 stops, the killed retry and the GEN_API2 build), D-1057, D-1058, D-1068, D-1071, D-1072 and D-1073.

## What is already known, stated plainly
- The 6-item step (GEN_API2) has not produced a hand-back at writing. Its outcome is not known. When this file is filled, the 6-item outcome is entered here as counts only (TO_FILL) and sets no target: no figure of it moves a target, the cap or the deadline of this file.
- The killed run of 27 Nov (the GEN_API1 retry, D-1048) is not a measurement and no figure from it is read. Its partial replies are not read, scored or used for any prompt or threshold.
- The 6-item step was held before any call on 28 Nov (D-1072: preflight refused the copied draw summary, 0 USD spent, no call). That hold stands as its own record; this file does not change it.
- This 18-item step is a development continuation of the 6-item pilot under the declared one-round choices below. It is not D-1022's 24-item step and not benchmark items. The 24-item benchmark step stays bound to AM-5 (the two earlier rounds) with its own go (O3, D-1073). This is named in the morning summary.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## Declared choices (D-1019, D-1020, D-1022), carried as an explicit extension
- Seven classes, with plain_opposition as the catch-all (top share 0.40, so cannot tell).
- A statement on a whole open article is split into one per wording.
- Class F counts equal plain supports and oppositions in any round (D-1020).
- Earlier-round text: the choices D-1022 declared for the 6-item step are extended to this 18-item development continuation by D-1073, and are not the benchmark's design:
  - one earlier version (round k-1), only for wordings of open articles already in previous_ids;
  - written under the revision's word band and share band, checked for share and form only;
  - stored on the build as earlier_wordings, which nothing reads yet;
  - produced in small-call mode only.
  These choices change what (a) counts, and they are fixed here.
- Sibling overlap of earlier texts is not checked in Python. The five-word copy count also covers earlier texts against sibling wordings.
- No statement is labelled in this step.

## Cards
- Cards: positions 7 to 24 of v2dev_1 in recorded seed order, 18 cards, taken by a select step from the existing 48-card folder. No new draw.
- The 48-card folder digest, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351 (the 27 Nov file's value; the full digest is checked again at select).
- The first six cards' digest, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea, is pinned so that the 18 are disjoint from the first 6 (select refuses any overlap).
- The 18-card digest and the counts from select (conditional slots, earlier-text slots, key_status, structural bound on calls): TO_FILL. Counts only reach the lead; no card text is read by the lead.
- select writes the full 40-hex commit id from git rev-parse in the worktree; the cards check resolves both sides to full ids; fill_check refuses a commit that is not 40 hex (D-1073).

## Targets (fixed now; reported beside each figure, never as passed or met)
- (a) Field first pass: at least 0.80.
- (b) Items assembled: at least 9 of 18.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry. It is read as "accepted in the final reply, under the one retry per field the settings allow", because the call log does not name the slot of each call. Its first pass also counts toward (a). If the 18 cards hold no conditional slot, the result is "not assessable".
(e) Cost: a cap of 20.00 USD
- The 20.00 USD figure is the operator's own line (the 11:07 eighteen-item line, D-1045's 22:16 note), an explicit approval and never the D-708 pre-approval. It is recorded as the one exception to D-1058's "each step still stays under 5 USD", under D-1073 (finding F1: the runner's check refuses any cap not under 5.0, so the runner takes an approved-figure constant of 20.0 with 0 < cap <= that constant). The cap is enforced in-process, may only be lowered, and sits inside the operator's 80 USD total for paid Claude API tries (D-1058, provider side) and the provider organisation's monthly limit. The running total against 80 and the live provider reading are named in the approval line's SORU and checked fresh before the call.
- (f) Stop line, as in the 27 Nov file, with its 18:41 amendment (below) and these additions:
  - A miss on (a) or (b) holds the Claude generator route. There is no second try and no further paid generation step. An unpaid counts-only diagnosis follows (as in D-1009).
  - A miss on (c) or (d) is reported beside its target and holds the route.
  - A refusal, the cap, an unresolvable model id or a deprecated model stops the run. That is not a measurement: no figure is read from it.
  - No infrastructure retry is allowed under this file. A stop of any kind (a refusal, the cap, the deadline, an unresolvable or deprecated model, a dead run) holds the route. Another try needs a new decision, a new dated file and the operator's own approval line.
  - The wall-clock deadline below is a stop like the cap. A deadline stop is not a measurement, and no figure is read from it.
  - Amendment carried (27 Nov 2026, 18:41 +03:00, G-20261127-1855 item 3): under the hand-off regime, wherever stop line (f) sends a miss to "the operator", the route holds, and the next step goes to Fable as a planning question, then to two blind Opus agents. The safe option wins if they differ. The operator gets one plain line in the morning summary. Unchanged: no second try and no further paid generation step after a miss on (a) or (b).

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, and the targets (a) to (f). No prompt or threshold is changed using these 18 replies.
- Batch minimum (O4, D-1073): the minimum of 16 is recorded on the 18 alone. A pooled 6 plus 18 figure is recorded only if both steps completed cleanly, is labelled "pooled across two runs", and is never assessed.

## Recorded only (no target)
Retries by kind, tokens, five-word copies, the class mix of the 18 cards, the pooled batch figure above (labelled), and the structural call bound from select. No M10, M4, red-line or kappa figure is drawn from these 18 items.

## The deadline
- generate runs from the role's start .cmd in cmd.exe, outside the session's command time limit. A claude -p session then runs only assemble, measure and status.
- run_values.json declares deadline_seconds and call_margin_seconds, both JSON integers above 0. deadline_seconds is generate's wall-clock budget, counted from its start. call_margin_seconds is the room kept for one call in flight. The SDK client is built with max_retries=0, so the room counts once and must be below the deadline, else preflight refuses.
- Before each call, the runner checks that the time elapsed plus that room stays within the deadline. When it does not, the run ends with ApiStop('deadline: ...'), the finally block writes the one close line with the spent figure, and measure reports the stop as not a measurement. A killed run is closed by close_killed.py with the declared target GEN_API3, dry run first, at the provider's figure; it is not a measurement.
- Run values (JSON integers): deadline_seconds 21600, call_margin_seconds 60.
  - Worst-case arithmetic: 2214 calls x 9.6 s + 60 s = 21314.4 s, at or under 21,600 s. The 2,214 figure is 18 items x 123 calls (the largest per-item count seen on the killed run). 9.6 s is the stand-in for a high latency percentile that is not measured (two times the 4.78 s average; the real-path probe's largest call was 7.47 s). Check on the filled file: fill_check.py --worst-calls 2214 --latency-seconds 9.6.
  - The margin 60 s is not multiplied by the call count: a call past the margin ends the run, so at most one call takes the whole margin.
- The O8 hold rule (D-1073): the deadline is fixed at 21,600 s and has no revision rule. Before open, if 18 x max(123, the largest per-item call count of the 6-item run) x 9.6 + 60 exceeds 21,600, the step is held for a new decision. The structural bound from select is recorded only and revises nothing.
- Time of day: the latest start is 21:30 on 28 Nov 2026 (+03:00); preflight refuses a start after it. A start on 28 Nov may end after midnight (only preflight and generate check run_date; assemble and measure skip the date). A later start uses the 29 Nov approval heading (opened 15:01, approval_day 2026-11-29) and run_date 2026-11-29, never a stretch of the 28 Nov line.
- An outer watch only alerts (MANIFEST.json older than 2 x 60 s while the process lives); it never kills before 21,600 + 600 s, and a kill after that counts as a dead run (D-1071 Q3).

## Order before money
- The preflight runs alone, in plain cmd.exe, on the real role S folders, before the intent is opened and before generate; the only problems it may then name are the not-yet-made intent, binding, inputs and LEAD_GO (D-1072 lesson, D-1073). Preflight writes no marker.
- The 20.00 intent is never opened early. The Linux suite starts only after the 6-item hand-back is read and every D-1070 Q2 condition holds (O9, Gate 0).
- Generate starts within 30 minutes of the inputs being made, after the provider reading of spend and limit and the deprecations reading dated that day.

## Bound files
- Bound commit: ba91ceef4e2ab86a100c893148b6c9a4f07cc522 (the 27 Nov file's commit; the seven files below are byte-identical at the lead's tip).
- File SHA-256 values at the bound commit, over LF bytes. The validator is tools/neg_synth.py validate(); the scorer is tools/score_neg_advisor.py.
  - config/neg_synth_v2.json: 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  - config/neg_synth_small_calls_v2.json: c179e4790e44a60f21626af0a8f18ba7ff88a3976658d84a3eb351d6a2301748
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/neg_synth_small.py: 1096528fe68c2d7fd78e276d6a848b379708ff7a070126871f7d83e4cae847d6
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth_cue.py: e568fb0d76ede3be4f7dee94a2abb0b3d02ec132762c522ea156cdbe5ca468f6
  - tools/score_neg_advisor.py: b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92
- Run-day values sit in the run file external/s05/GEN_API3/run_values.json, never in the runner and never hashed here (it holds this file's own SHA-256). It holds the keys of GEN_API2's file plus approval_day (2026-11-28, or 2026-11-29 after the latest start), deadline_seconds (21600) and call_margin_seconds (60); the lead fills the rest on the run day.
- The runner external/s05/GEN_API3/launch.py: SHA-256 (LF) TO_FILL.
- The lead-side steps external/s05/GEN_API3/lead_steps.py: SHA-256 (LF) TO_FILL.
- Other GEN_API3 files (select, close_killed, fill_check, the tests): SHA-256 (LF) TO_FILL.
- GEN_API1's and GEN_API2's runners and lead steps are unchanged at their recorded hashes.
- Tests on fakes, final bytes: TO_FILL (the laptop-light runs and, after Gate 0, the Linux suite and the Windows suite; the D-1071 Q1 rule is reused).

## Labelling of these items (a later step, D-1032, D-1057)
No labelling happens in this step. When the generated items are labelled later:
- the rounds stay as planned: two blind rounds (Opus and Haiku), with open items settled by two blind Opus agents and metrics computed in code;
- then a fresh, read-only Fable agent reviews the finished labels as the last step. It sees the items, the final labels and the reasons, but not who gave them, and says per item acceptable or not, with a short reason;
- an item it does not accept goes back to a new blind round on that item only, then the Opus settlement, then Fable again, until Fable accepts. Accepted items stay closed;
- there is no round limit. An item that comes back three times gets one plain line to the operator, and the work goes on;
- each return is a paid step under the usual rules;
- cue screen: the operator-declared cue rule stays as written, the sibling-count flag is reported beside it (D-1057);
- conditional statements: D-748 stays; the stance of rows marked conditional is computed separately, for information only; no such row is dropped, and none enters the headline figure.

## Before any paid try
- a decision: held (D-1073);
- this file FINAL and committed: not yet (DRAFT);
- the operator's own approval line under its own heading: TO_FILL (heading text);
- a new launch folder, a new intent and a passing preflight: not yet; the lead makes them on the run day.
The 27 Nov file's threat model applies unchanged, including the fresh provider reading of spend and limit before the call.
