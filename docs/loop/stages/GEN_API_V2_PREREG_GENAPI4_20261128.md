# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, a second try with a fixed prompt, pilot of 2 items then main of 6 (GEN_API4, 28 November 2026)

Status: FINAL (29 Nov 2026, lead; drafted 28 Nov 2026). Written before any reply of this generator on cards 7 to 14 exists. The DRAFT's fill-ins are filled below after the rented subset check of D-1086 and the runner suites (rented test_launch.py 617 of 617; test_close_killed.py, laptop-only, 151 of 151 on the laptop); the main cards' digest was taken by the main step's own select before any reply; no target, cap or rule of the DRAFT was changed. Nothing in a target, a cap or a rule changes after a reply exists. A later change is a new dated file.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_20261127.md (FINAL, the record of GEN_API1) nor docs/loop/stages/GEN_API_V2_PREREG_GENAPI3_20261128.md (DRAFT). Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model (D-1040), its labelling section and its 18:41 amendment (27 Nov 2026, G-20261127-1855 item 3: under the hand-off regime a miss that goes to "the operator" holds the route, goes to Fable as a planning question, then to two blind Opus agents, the safe option winning if they differ; one plain line to the operator in the morning summary).

Decision ids: D-1011, D-1013, D-1019, D-1020, D-1021, D-1022 (as in the 27 Nov file), D-1078 (the GEN_API2 counts, background only), D-1079 (the operator's choice of a new try and the waiver), D-1080 (the plan, the pilot), D-1081 (the standing approval), D-1082 (the remedies), D-1084 (the latest-start rule lifted tonight only).

## What is known, stated plainly
- The first try (GEN_API2, 6 items) did not assemble enough items. The D-1078 counts are background and set no target.
- The prompt changes (C1 to C6, K1 to K5) and the remedies (R1 to R3, with the later review fixes) were fitted to the failures of that try: the 9 residual codes of the GEN_API2 replay (example rule off, sizing only: item_1 words 1; item_2 reply_form 2, earlier_overlap_revision 1; item_3 words 1; item_5 reply_form 2; item_6 earlier_overlap_revision 1). Only the new items test them.
- The example-rule-off counterfactual gave 1 of 6 items with zero problems, so (b) is the weak point.
- The residual under the new code with the example rule on is unmeasured. Nothing free can show whether the model obeys, how often it still copies the revision, the at-allowance rate, or how cards 7 to 14 differ.
- The odds of (b) are estimated at about even (Fable: 3 of 6 about 50 percent, range 40 to 60). They hold only if C1 to C3 bring example copy near zero. The pilot as a whole is estimated lower (about 40 percent as reviewed, held down by (c); about 55 to 60 percent with the round 1 fixes). A pass does not open the 18-item step, which needs its own line.
- Cards 7 to 12 of the first plan are not used: the pilot takes positions 7 and 8 and the main step positions 9 to 14, so both steps are new to every earlier try.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## Two steps
- Pilot: 2 items, positions 7 and 8 of v2dev_1 in recorded order, cap 0.50 USD, never exceeded. Expected about 0.40 USD (2 x 63.8 calls x 0.003956 USD per call); the old call rate alone gives 0.505, so the select call bound for positions 7 and 8 is checked against 0.50 before the approval line.
- Main: 6 items, positions 9 to 14, cap 2.00 USD. It runs only if the pilot does not miss, also if it starts at night (D-1084). Expected about 1.2 to 1.7 USD.
- A pilot miss means no main run (D-1080). Pilot and main are separate runs with separate launch folders, intents and headings.

## Declared choices (D-1019, D-1020, D-1022), carried word for word
- Seven classes, with plain_opposition as the catch-all (top share 0.40, so cannot tell).
- A statement on a whole open article is split into one per wording.
- Class F counts equal plain supports and oppositions in any round. The design's "in round k" was dropped and accepted as built (D-1020). The simulated figures of D-1019 were measured with this rule.
- Earlier-round text, for this step only and not as the benchmark's design (D-1022):
  - one earlier version (round k-1), only for wordings of open articles already in previous_ids;
  - written under the revision's word band and share band, checked for share and form only;
  - stored on the build as earlier_wordings, which nothing reads yet;
  - produced in small-call mode only.
  These choices change what (a) counts, and they are fixed here.
- Sibling overlap of earlier texts is not checked in Python. The five-word copy count below also covers earlier texts against sibling wordings.
- No statement is labelled in this step. The labelling of conditional statements is held for the operator (D-1022, the D-748 stance).
- retries_per_field 1 (neg_synth_v2.json), so one retry round per field.

## What changed against the 27 Nov file (fixed before any reply)
- Config, config/neg_synth_small_calls_v2.json edited in place, schema name kept: C1 to C6 of the plan (the worked-example rule, new example sentences, the retry reasons, variant_descriptions and statement_retry, the next-word sentence, purpose and limits_note). No allowance figure changes.
- Code, tools/neg_synth_small.py only, behind the new v2-only keys: K1 to K5, and R1 to R3 with the round 1 fixes as built. The v1 file behaves byte for byte as before (proofs compare prompts and retry fields).
- Unchanged: config/neg_synth_v2.json, tools/neg_synth.py, tools/neg_synth_api.py, tools/neg_synth_cue.py, tools/score_neg_advisor.py.
- The earlier call and its retry contexts are shown the slot's current revision, and the revision's retry context the kept earlier version, amending D-1018 (D-1082 O2).
- The remedies serve (a), (d) and the residual codes; no claim is made that they serve (c) (the D-1078 counts did not diagnose the 7 band misses).

## First reply and retry under the new paths
The arithmetic is that of the GEN_API4 runner (its launch.py, recorded under Bound files), built from GEN_API3's. The definitions it takes from the GEN_API1 runner are: a field's first pass is its first writing judged by reply_problems, with the slot-of-five definition of (a) kept word for word (a slot's five versions count as one field of five); the retry is the one retry per field the settings allow; (d) is read by conditional_accepted, which reads only the final reply of the slot.
- A statement refresh (R2b) is a new first writing. After a refresh, the statement's failing versions are computed again from the current body, and at most one retry follows in an explicit pass after the refresh. Refresh calls are marked apart in the call log.
- A revision or earlier version rewritten after a slot retry (round 1 finding 4) is likewise a new first writing, with at most one retry after it. Its calls are marked apart as rewritten-pass calls.
- How (a) counts: the first pass of each new first writing counts in the denominator and, if accepted without a retry, in the numerator. A refresh or a rewritten pass adds its own first writing to (a); the original first pass of the field is not removed or recounted. A field that fails its first pass and is then accepted after a retry counts as a miss for (a).
- How (d) counts: (d) reads the final reply of each conditional slot. A slot passes if its final reply is accepted after at most one retry per first writing. Under the new paths a slot can have a first call, a refresh, and then one retry; the single retry after the refresh counts as the one retry of that new first writing, not as a second retry. A slot that needed two retries after one first writing is a miss. Because conditional_accepted reads only the final reply, this reading is stated here, before any reply, and the count of such slots is recorded.
- If the cards of a step hold no conditional slot, (d) is "not assessable" for that step. It is never read as met.

## Targets (fixed now at the 27 Nov values, none lowered; reported beside each figure, never as passed or met)
- (a) Field first pass: at least 0.80, with the same slot-of-five definition.
- (b) Items assembled: at least 3 of 6 on the main step.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry, read as above.
- (e) Cost: a cap of 0.50 USD for the pilot and 2.00 USD for the main step, enforced in-process, never exceeded, may only be lowered. Pilot and main sit inside the 5 USD per-step rule's figures only as the operator's declared caps, within the operator's 80 USD total for paid Claude API tries (D-1081, provider side; about 13.2 of 80 used before these two steps, read fresh from the spend store and the provider before the call).

### How each target reads on 2 items, for the pilot (D-1080: "same targets")
D-1080 gives the same targets for a pilot of 1 or 2 items and says a pilot miss means no main run. It does not say how (b) and (c) read on 2 items. The readings below were settled by D-1085 (two blind Opus agents) before any reply:
- (a) at least 0.80 over the 2 items' fields, same definition. Read as written.
- (b) 3 of 6 is one half, which on 2 items could be read as 1 of 2, a reading with far less margin. The stricter reading is taken: both items assembled (2 of 2). One item assembled is a miss of (b) in the pilot. (D-1085: both agents.)
- (c) at least 0.90 of the first revision calls inside the band 0.30 to 0.70, over the pilot's calls (about 14 first revisions expected in 2 items, so 0.90 allows one miss). Read as written, with no rounding in the item's favour: with 14 or fewer first revisions, one miss is allowed only if the share still reaches 0.90 exactly. The pilot passes (c) at 0.90 or more, computed, not rounded. (D-1085: both agents.)
- (d) read on the conditional slots of positions 7 and 8 only. If select reports no conditional slot in those two cards, (d) is "not assessable" for the pilot, which is neither a pass nor a miss, and the pilot is judged on (a), (b), (c), (e). The main step must still report at least one conditional slot in positions 9 to 14, else (d) is declared not assessable before any reply. A pilot "not assessable" on (d) does not block the main run (D-1085: both agents).
- (e) 0.50 USD, never exceeded; a cap stop is a loss and not a measurement.
- A pilot miss on any of (a) to (d) means no main run (D-1080). A pilot miss of any kind holds the route and goes to Fable and two blind Opus agents; it does not end the route by itself (D-1085: the two agents differed, the safe option taken: hold, reversible, no money). Only a miss of (a) or (b) in the main run ends the route under (f).

## (f) Stop line, for this second try
- A miss on (a) or (b) ends the Claude generator route for this beta, with no third try. An unpaid counts-only diagnosis follows (as in D-1009). Only the operator's own new line changes that.
- A miss on (c) or (d) alone holds the route and goes to Fable and two blind Opus agents (safe option wins if they differ). No further paid try without a new pre-registration, new items and the operator's line.
- A stop of any kind (a refusal, the cap, the deadline, an unresolvable or deprecated model, a dead run, an error) is not a measurement: no figure is read from it. No infrastructure retry is allowed under this file; another try needs a new decision, a new dated file and an approval line.
- A pass of the main step does not open the 18-item step. That has its own line.

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, and the targets (a) to (f). The batch minimum of 16 is sized for 24 items and is not assessed on 2 or 6. D-1079 gave the waiver of the 27 Nov file's line 58 ("No prompt or threshold is changed using these 6 replies") for the prompt changes made before this try. For the new items, no prompt or threshold is changed using these replies (pilot or main). No pooled figure across GEN_API2 and these steps is assessed.

## Recorded only (no target)
example_copy, at_allowance and parse_loss counts; retries that replaced a filled version (expected 0); refresh calls; rewritten-pass calls; calls by kind; retries by kind, tokens, five-word copies, the class mix of the cards; the largest prompt token count against the 3,500 limit. The 4b fake-reply shares of the dry run are plumbing only and not a measurement. No M10, M4, red-line or kappa figure is drawn from these items.

## Cards
- Pilot: positions 7 and 8 of v2dev_1 in recorded seed order. Main: positions 9 to 14. Taken by a select step from the existing 48-card folder. No new draw. The 48-card folder digest, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351. The first six cards' digest, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea, is pinned so that cards 7 to 14 are disjoint from the first 6 (select refuses any overlap).
- Pilot cards (positions 7 and 8), from role S's select of 29 Nov 2026 (S_GENAPI4_PILOT_SELECT.json and S_GENAPI4_PILOT_DIGESTS.json; select schema gen-api4-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7): cards digest, SHA-256 10ccc178fc58d86fa73e445df9c87bd3d47e6580f082f7dbec1222a8a1a167cd; 2 conditional slots, 8 earlier-text slots, 417 planned fields; the folder digest and the first six cards' digest as pinned above (both equal). Key status and a structural bound on calls were not reported by select and are not used by any target here. Counts only reach the lead; no card text is read by the lead.
- Main cards (positions 9 to 14), from role S's main select of 29 Nov 2026, run before any reply of either step (S_GENAPI4_MAIN_SELECT.json; same schema, set and commit; select checked that positions 7 and 8 are the pilot's cards, pilot_cards_sha256 10ccc178fc58d86fa73e445df9c87bd3d47e6580f082f7dbec1222a8a1a167cd): cards digest, SHA-256 9f8812760142c3599fce915fbac08fff54f62b45344e66560521dbc3bdebafd5; 8 conditional slots, 34 earlier-text slots, 1121 planned fields; key status 45 decidable and 5 cannot tell; the folder digest and the first six cards' digest as pinned above (both equal).

## Run day, approval and time
- Approval: the operator's standing approval of D-1081 (undated, up to 80 USD in total), with each run's own heading named for its step ("yeni istemle"), written by the lead on his word only after the plan's conditions are green. Pilot heading figure 0,50 dolar; main 2,00 dolar.
- D-1084: the latest-start rule (21:30) is lifted for tonight's pilot only; every other condition stands. The main step keeps its 2.00 USD cap and the rule that it runs only if the pilot does not miss, also at night. If the run passes midnight, run_date and approval_day are written as they fall (the day on which the run starts and the day it passes into), with D-1081 named as the undated standing approval.
- Deadline mechanics as in the GEN_API3 file: deadline_seconds and call_margin_seconds in run_values.json, a call past the margin ends the run as a stop. For the 6-item main step 6 x 123 x 9.6 + 60 = 7,144.8 s (deadline_seconds 7145, the figure rounded up as for the pilot and as run_values_main.json carries; the DRAFT's 7200 was corrected at FINAL, before any reply, after the two FINAL checks found the two figures differ); for the 2-item pilot 2 x 123 x 9.6 + 60 = 2,421.6 s (deadline_seconds 2422); call_margin_seconds 60 in both.

## Bound files (filled at FINAL)
- Bound commit: b7febf482866c34be40252ba5dcc931d49744ec7 (the lead's merge of wed/genapi4-linear 9ecce606 under D-1086, after ROUTE_GATE_G_9ecce606: 64 PASS, the 11 known reds, none unexpected, 805, 806 and 807 PASS; 9ecce606 replays the reviewed module fix of wed/genapi4-fix with its module files byte-equal to f4e1711e).
- File SHA-256 values at the bound commit, over LF bytes (five of the seven bound files are byte-identical to ba91ceef):
  - config/neg_synth_v2.json: 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  - config/neg_synth_small_calls_v2.json: 26f7e3713209998e604995c31fa12cb3a16a02561d64056b794031e38f57226d
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/neg_synth_small.py: 556355d9e6cd3f2e2bed7f3fbee309402cb55b4adbdaa8cdac48844f2c716022
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth_cue.py: e568fb0d76ede3be4f7dee94a2abb0b3d02ec132762c522ea156cdbe5ca468f6
  - tools/score_neg_advisor.py: b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92
- Runner files, LF SHA-256 (the files the rented suite ran, snapshot runner_snapshots/20261128f):
- Runner external/s05/GEN_API4/launch.py: 32c0e08d284284e2045bbb4eddf9094c05cd661cd3d5fa47df941386d7935cb7
- Lead steps external/s05/GEN_API4/lead_steps.py: e1c7abf2afbbec88ee3a7ec11f0c956e5cf91fb5c16d7199617c2101cd64e9ab
- Run values external/s05/GEN_API4/run_values.json (step pilot; filled by the lead on the run day, its keys and template values as the README states)
- Other GEN_API4 files: close_killed.py 155a25c918e93e150dec2f38cd00d0d0078e0595d241d5f45f2c18bad2869b00; fill_check.py e111f3202cbffaab99014ff37c6987e3b9d3b69f34c6dc5189af9363979dc691; test_launch.py 8f4dcf8f8b374c7f794f600126e0bbd05bf94af36063fa060003a53915f39055; test_close_killed.py 4b4135390854fd5662c7a95f752f0daa218f881b6f00e94bfe40f7c27991ba8e; test_fill_check.py 09f8843e69ed6790a896116b68e928849a8e5a0bc6a7458aa99e95cc106a663c; README.txt 82a1f1c5a64d3f17cb95d942f2775f5f48fe93920e0e59286f702c1391213bb2; run_values_main.json 1390925caf5215b9f1a1bf1c87a8501fe1172a1e0da0d74b75c62dc5a82e8f0e (its template as the suite ran it; like run_values.json, its run-day keys are filled by the lead).
- Test totals: rented Linux suite at b7febf48 (shimmer-loop-suite-genapi4-20261128t202531): test_launch.py PASS 617 of 617 (main 318 of 318); test_close_killed.py exits 1 there because close_killed.py loads the GEN_API1 to GEN_API3 runner files from main-checkout Windows paths (a laptop-only test), and on the laptop it gives PASS 151 of 151; test_fill_check.py 68 of 68 on the laptop. The one change after the first rented suite (602 of 603) was the pilot's fixture seed base in test_launch.py (main base + 4), reviewed by two blind Opus agents (both ACCEPT-WITH-NOTE, note checked); launch.py was not changed.
- GEN_API2's and GEN_API3's files are never edited; their LF hashes are recorded before and checked after the GEN_API4 copy is made.

## Labelling of these items (a later step, D-1032)
As in the 27 Nov file: no labelling in this step; two blind rounds (Opus and Haiku), open items settled by two blind Opus agents with metrics computed in code, then a fresh read-only Fable review of the finished labels, returns until accepted, an item that comes back three times gets one plain line to the operator, each return a paid step under the usual rules.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference. Development only, never the final test.

## Points settled by D-1085 before any reply
1. (b) on 2 items: both items assembled.
2. (c) on the pilot: 0.90 computed exactly, no rounding.
3. (d) on the pilot: not assessable is neither a pass nor a miss; it is never read as met.
4. A pilot miss of any kind holds the route (no main run); it does not end it (D-1085, the safe option where the agents differed).
