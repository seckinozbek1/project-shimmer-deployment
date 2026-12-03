# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, card 7 skipped after three provider-refusal stops (fallback F1), pilot of 2 items on positions 8 and 9 then main of 6 on positions 10 to 15 (GEN_API7, 29 November 2026)

Status: FINAL (29 Nov 2026, lead). Written after the GEN_API6 pilot stopped at exhausted_stop and before any reply of this try exists. Its fill-ins were filled after the runner suites, the review and role S's selects. Nothing in a target, a cap or a rule changes after a reply of this try exists. A later change is a new dated file.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_GENAPI6_20261129.md (FINAL, the record of the stopped GEN_API6 pilot), nor the GEN_API5 or GEN_API4 files, nor any earlier file. Its text is the GEN_API6 file's, carried word for word except where a section says what changed. Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model (D-1040) and its labelling section. The 18:41 amendment of 27 Nov (a miss that goes to "the operator" goes to Fable and two blind Opus agents) is replaced on this route by D-1088: one Fable plan decides; when a paid try stops, the cause is counted unpaid, one Fable writes the shortest fix, the fix is built and the try restarts under its own heading line, within the operator's money limits.

Decision ids: D-1011, D-1013, D-1019, D-1020, D-1021, D-1022 (as in the 27 Nov file), D-1078 (the GEN_API2 counts, background only), D-1079 (the operator's choice of a new try and the waiver), D-1080 (the plan, the pilot), D-1081 (the standing approval), D-1082 (the remedies), D-1084 (the latest-start rule lifted), D-1085 (the pilot readings), D-1086 (the module landed after a rented subset check), D-1088 (the operator's word of 29 Nov 00:31 and 00:33: one Fable, fix and retry).

## What is known, stated plainly
- The GEN_API4 pilot (29 Nov 2026 00:21 to 00:23) stopped on one provider refusal on its 29th call, on card 7: 29 calls, 0.0866 USD, not a measurement.
- The GEN_API5 pilot (29 Nov 2026 02:22:58 to 02:26) stopped at its ceiling of 4 refusals: 43 calls, 0.1596 USD, 0 of 2 items, all on card 7, not a measurement.
- The GEN_API6 pilot (29 Nov 2026 03:24:27 to 03:26:57), in which a refused send was sent again up to 3 more times, stopped at exhausted_stop 2: 43 sends in 37 calls, 0.1346 USD, 0 of 2 items, not a measurement. Role S's send log (counts only): the two exhausted calls were both statement calls (calls 28 and 37), all 8 refused sends gave 0 output tokens, and no other call kind had a refused send (article 5, revision 11, earlier 8, agreed 1 calls). The run was still inside card 7, which has never completed in any try; card 8 and cards 9 to 15 hold no reply.
- Fable's reading (D-1088): fallback F1 of the GEN_API6 file applies (exhaustion on card 7 only, one call kind, no cap stop). The evidence does not separate card 7's subject from the statement template, since only card 7 has been tried; skipping card 7 is also the test that separates them.
- The first try (GEN_API2, 6 items) did not assemble enough items; it made 145 statement calls on other cards with no refusal. The D-1078 counts are background and set no target.
- The prompt changes (C1 to C6, K1 to K5) and the remedies (R1 to R3) were fitted to the failures of GEN_API2. Only new replies test them. The stopped replies of GEN_API4, GEN_API5 and GEN_API6 on card 7 are read into no figure and change no prompt or threshold.
- A pass does not open the 18-item step, which needs its own line.

## What changed against the GEN_API6 file (fixed before any reply of this try)
- Fallback F1 (D-1088): card 7 is named "provider-refused, not generated" and is never selected again. The pilot takes positions 8 and 9 of v2dev_1 in recorded seed order and the main step positions 10 to 15. Runner only: external/s05/GEN_API7 is a copy of external/s05/GEN_API6 (never edited) with the positions changed (SKIPPED_CARDS 1: position 7 is neither selected nor checked as a pilot card; its digest is recorded in the select summary) and one recording-only field, the item, added to every send-log row. Resends, both ceilings, the cap check and every other behaviour are those of GEN_API6.
- Strict (b), reported beside the figure and never gating: the pilot's (b) is read on positions 8 and 9 (2 of 2); beside it the strict figure counts card 7 as not assembled (at most 2 of 3). The main step's (b) is x of 6; beside it the strict figure x of 7.
- No module change: the bound commit and the seven bound files are those of the GEN_API4, GEN_API5 and GEN_API6 files. Prompts, model, bands, retries_per_field, REFUSAL_RESENDS 3, exhausted_stop (pilot 2, main 4), refusal_stop (pilot 40, main 100), the targets, the caps and the readings of D-1085 are unchanged.
- Fallbacks carried, so the loop does not stop again for a choice: F2, if exhaustion ends the run on card 8 or 9 too, or the per-call log shows cuts at one call kind across cards, a reworded clause of config/neg_synth_small_calls_v2.json at a new bound commit with its rented subset check; F3, if exhaustion has no pattern or the cap stops the run, stop for the night: a model change or a higher pilot cap is the operator's.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## Two steps
- Pilot: 2 items, positions 8 and 9 of v2dev_1 in recorded order (position 7 skipped), cap 0.50 USD, never exceeded. Expected about 0.40 USD.
- Main: 6 items, positions 10 to 15, cap 2.00 USD. It runs only if the pilot does not miss, straight after it, also at night (D-1084, D-1088). Expected about 1.2 to 1.7 USD.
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

## First reply and retry
As in the GEN_API4 file, word for word, with the refusal and resend reading above. The arithmetic is that of the GEN_API7 runner (its launch.py, recorded under Bound files). A field's first pass is its first writing judged by reply_problems, with the slot-of-five definition of (a) kept word for word; the retry is the one retry per field the settings allow; (d) is read by conditional_accepted, which reads only the final reply of the slot. A refresh or a rewritten pass is a new first writing with at most one retry after it, counted in (a) as the GEN_API4 file says. If the cards of a step hold no conditional slot, (d) is "not assessable" for that step. It is never read as met.

## Targets (the 27 Nov values, none lowered; reported beside each figure, never as passed or met)
- (a) Field first pass: at least 0.80, with the same slot-of-five definition.
- (b) Items assembled: at least 3 of 6 on the main step.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry, read as in the GEN_API4 file.
- (e) Cost: a cap of 0.50 USD for the pilot and 2.00 USD for the main step, enforced in-process, never exceeded, may only be lowered, within the operator's 80 USD total for paid Claude API tries (D-1081, provider side; read fresh from the spend store before the call).

### How each target reads on 2 items, for the pilot (D-1085, carried)
- (a) at least 0.80 over the 2 items' fields, same definition.
- (b) both items assembled (2 of 2). One item assembled is a miss of (b) in the pilot. Strict (b) beside it, card 7 counted as not assembled (of 3), not gating.
- (c) at least 0.90 of the pilot's first revision calls inside the band, computed exactly, not rounded.
- (d) read on the conditional slots of positions 8 and 9 only (3 such slots by the GEN_API7 select); "not assessable" is neither a pass nor a miss and does not block the main run.
- (e) 0.50 USD, never exceeded; a cap stop is a loss and not a measurement.
- A pilot miss on any of (a) to (d) means no main run and holds the route; under D-1088 one Fable plans the next step. Only a miss of (a) or (b) in the main run ends the route under (f).

## (f) Stop line, for this try
- A miss on (a) or (b) in the main run ends the Claude generator route for this beta. Only the operator's own new line changes that.
- A miss on (c) or (d) alone holds the route; one Fable plans the next step (D-1088).
- A stop of any kind (either refusal ceiling, the cap, the deadline, an unresolvable or deprecated model, a dead run, an error) is not a measurement: no figure is read from it. Under D-1088 the cause is counted unpaid, one Fable writes the shortest fix, and the next try is a new dated file with its own heading line, within the 80 USD total and the step caps.
- A pass of the main step does not open the 18-item step. That has its own line.

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, REFUSAL_RESENDS, exhausted_stop, refusal_stop, and the targets (a) to (f). The batch minimum of 16 is sized for 24 items and is not assessed on 2 or 6. For these items no prompt or threshold is changed using these replies (pilot or main), nor using the stopped GEN_API4, GEN_API5 and GEN_API6 replies. No pooled figure across GEN_API2, GEN_API4, GEN_API5, GEN_API6 and these steps is assessed.

## Recorded only (no target)
provider_refusals (refused sends), refusal_resends, exhausted_calls, calls with at least one refused send by kind, the per-call log; example_copy, at_allowance and parse_loss counts; retries that replaced a filled version (expected 0); refresh calls; rewritten-pass calls; calls by kind; retries by kind, tokens, five-word copies, the class mix of the cards; the largest prompt token count against the 3,500 limit. No M10, M4, red-line or kappa figure is drawn from these items.

## Cards
- Pilot: positions 8 and 9 of v2dev_1 in recorded seed order. Main: positions 10 to 15. Position 7 is skipped (provider-refused, not generated). Taken by a select step from the existing 48-card folder. No new draw. The 48-card folder digest, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351. The first six cards' digest, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea, is pinned so that cards 7 to 14 are disjoint from the first 6.
- Pilot cards (positions 8 and 9), from role S's GEN_API7 select of 29 Nov 2026 before any reply of this try (S_GENAPI7_SELECT.json; select schema gen-api7-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7): cards digest, SHA-256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604; 3 conditional slots, 0 earlier-text slots, 185 planned fields; key status 7 decidable and 4 cannot tell; skipped card 7's digest, SHA-256 c6ae3b8d2d51e356b6b4c58a4d8efec8f26e5912eaedd0a3583fe1f2bf072e6d (recorded, not pinned); the folder digest and the first six cards' digest as pinned above (both equal).
- Main cards (positions 10 to 15), from role S's GEN_API7 main select of 29 Nov 2026, before any reply (select checked that positions 8 and 9 are the pilot's cards, pilot_cards_sha256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604): cards digest, SHA-256 1d00068fcd2b73fb0f9c27eab2b2595154e8854dd7ffa6d8546d58a06eac4abf; 6 conditional slots, 38 earlier-text slots, 1139 planned fields; key status 42 decidable and 6 cannot tell; the folder digest and the first six cards' digest as pinned above (both equal).

## Run day, approval and time
- Approval: the operator's standing approval of D-1081 (undated, up to 80 USD in total), with each run's own heading written by the lead (D-1088: without asking him, within his limits). Before this try the API total is about 13.9 of 80 USD. Pilot heading figure 0,50 dolar; main 2,00 dolar.
- Deadline mechanics as in the GEN_API4 file: for the 2-item pilot deadline_seconds 2422, for the 6-item main step deadline_seconds 7145; call_margin_seconds 60 in both.

## Bound files (filled at FINAL)
- Bound commit: b7febf482866c34be40252ba5dcc931d49744ec7 (as in the GEN_API4 file; no module change in this try).
- File SHA-256 values at the bound commit, over LF bytes (as in the GEN_API4 file):
  - config/neg_synth_v2.json: 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  - config/neg_synth_small_calls_v2.json: 26f7e3713209998e604995c31fa12cb3a16a02561d64056b794031e38f57226d
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/neg_synth_small.py: 556355d9e6cd3f2e2bed7f3fbee309402cb55b4adbdaa8cdac48844f2c716022
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth_cue.py: e568fb0d76ede3be4f7dee94a2abb0b3d02ec132762c522ea156cdbe5ca468f6
  - tools/score_neg_advisor.py: b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92
- Runner files, LF SHA-256 (the files the rented suite ran, snapshot runner_snapshots/20261129h):
- Runner external/s05/GEN_API7/launch.py: 7bec514f230b9251fcce51e8e0ea34d678a67cec32df12bf60f247b95c4adf42
- Lead steps external/s05/GEN_API7/lead_steps.py: 9087e86d07f8bc19413c78f4b8cb78097f3fd8ded752ce5c3366135870868770
- Run values external/s05/GEN_API7/run_values.json (step pilot; filled by the lead on the run day, its keys and template values as the README states)
- Other GEN_API7 files: close_killed.py a467bc2e694f1a1053b17c54a62e132237a5686eaab13cc01069fd3c6e3b0268; fill_check.py 106790bdcc41f1583a7dcb6167b0d5426ff47526c98f6086ccae9528c4a44d12; test_launch.py 5af97c35337adb671fe45e205b1baee400b072c40a55734db40f4fe7df85846a; test_close_killed.py ba3b2f0f8e7abe9ea775731ab1e02f6249f35236d8d9ede12063281b62932a06; test_fill_check.py bfa54323eca3ba2e98b3c93d114549ba728e2dcee2890051235e12737d8a0ff0; README.txt 0d9bfdf42951dc948559afaef4222e30bad2456e596147fbadba4b00d849d0ae; run_values_main.json 923e07b75d1592b7efe369189440b56046b86c083d54737111eb5d40186771e8 (its template as the suite ran it; its run-day keys, pilot_cards_sha256 among them, are filled by the lead).
- Test totals: rented Linux suite at b7febf48 on this runner (shimmer-loop-suite-genapi7-20261129t005256, 0.473 USD): test_launch.py PASS 676 of 676 (pilot 324 of 324, main 351 of 351); test_close_killed.py exits 1 there for the known laptop-path reason and gives PASS 315 of 315 on the laptop; test_fill_check.py PASS 76 of 76 on the laptop. The cf140f9a fixture date fix (the fixture reads the run day once) is part of this test_launch.py.
- Review: one blind Opus review of the GEN_API7 diff against GEN_API6 found the slices, the pilot_cards rule, the item field, the names and the unchanged values correct, with two notes accepted without change: the fixture date fix is an extra test-only change (deliberate), and the skipped-count check in select cannot fail with these step values (kept as a guard only).
- GEN_API4's, GEN_API5's and GEN_API6's files are never edited; their LF hashes are recorded before and checked after the GEN_API7 copy is made.

## Labelling of these items (a later step, D-1032)
As in the 27 Nov file: no labelling in this step.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference. Development only, never the final test. Card 7 is skipped after three stopped tries, so the items are those the provider let through; the stopped replies are read into nothing. A resent call's figures are of the outputs the provider's classifier let through.
