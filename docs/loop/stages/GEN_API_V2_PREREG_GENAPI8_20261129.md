# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, main step of 6 items on positions 11 to 18 with 2 spare cards and provider-refused cards abandoned in the run, standing on the GEN_API7 pilot (GEN_API8, 29 November 2026)

Status: FINAL (29 Nov 2026, lead). Written after the GEN_API7 main step stopped at exhausted_stop on its first card and before any reply of this try exists. Its fill-ins were filled after the runner suites, the review and role S's select. Nothing in a target, a cap or a rule changes after a reply of this try exists. A later change is a new dated file.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_GENAPI7_20261129.md (FINAL, the record of the GEN_API7 pilot and of its stopped main step), nor the GEN_API6, GEN_API5 or GEN_API4 files, nor any earlier file. Its text is the GEN_API7 file's, carried word for word except where a section says what changed. Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model (D-1040) and its labelling section. The 18:41 amendment of 27 Nov (a miss that goes to "the operator" goes to Fable and two blind Opus agents) is replaced on this route by D-1088: one Fable plan decides; when a paid try stops, the cause is counted unpaid, one Fable writes the shortest fix, the fix is built and the try restarts under its own heading line, within the operator's money limits.

Decision ids: D-1011, D-1013, D-1019, D-1020, D-1021, D-1022 (as in the 27 Nov file), D-1078 (the GEN_API2 counts, background only), D-1079 (the operator's choice of a new try and the waiver), D-1080 (the plan, the pilot), D-1081 (the standing approval), D-1082 (the remedies), D-1084 (the latest-start rule lifted), D-1085 (the pilot readings), D-1086 (the module landed after a rented subset check), D-1088 (the operator's word of 29 Nov 00:31 and 00:33: one Fable, fix and retry).

## What is known, stated plainly
- Card 7 stopped three pilots (GEN_API4 00:21 to 00:23, GEN_API5 02:22:58 to 02:26, GEN_API6 03:24:27 to 03:26:57; 115 calls, 0.3808 USD in all, 0 items); in GEN_API6 two statement calls were refused on all 4 sends with 0 output tokens. None is a measurement.
- The GEN_API7 pilot (29 Nov 2026 04:18:57 to 04:23:34, positions 8 and 9, card 7 skipped under fallback F1) completed: 2 of 2 items, 49 calls, 0 refusals, 0.1986 USD. Figures beside its targets: (a) 185 of 185 fields first pass, 1.00 (target 0.80); (b) 2 of 2 (target 2 of 2; strict 2 of 3); (c) 11 of 11 first revisions inside the band (target 0.90); (d) 3 of 3 conditional slots accepted; (e) 0.1986 of 0.50 USD. No pilot miss. This is the measurement the main step stands on.
- The GEN_API7 main step (04:29:03 to 04:33:40, positions 10 to 15) stopped at exhausted_stop 4 on position 10, its first card: 65 sends in 53 calls, 0.2310 USD, 0 of 6 items, not a measurement. Role S's send log (counts only, with the item): every send was on position 10; four calls of three kinds (call 11 revision, call 12 earlier, calls 33 and 53 statement) were each refused on all 4 sends with 0 output tokens; the card's other calls were answered. Positions 11 to 15 hold no reply.
- Fable's reading (D-1088): the refusals follow some cards (7 and 10), not one call kind, and resends never help; neither F2 nor F3 of the GEN_API7 file fits its wording, so the D-1088 rule governs: F1 generalised.
- The first try (GEN_API2, 6 items) did not assemble enough items; it made 145 statement calls on other cards with no refusal. The D-1078 counts are background and set no target.
- The prompt changes (C1 to C6, K1 to K5) and the remedies (R1 to R3) were fitted to the failures of GEN_API2. Only new replies test them. The stopped replies on cards 7 and 10 are read into no figure and change no prompt or threshold.
- A pass does not open the 18-item step, which needs its own line.

## What changed against the GEN_API7 file (fixed before any reply of this try)
- Main step only. The GEN_API7 pilot stands for this main run: it did not miss, and the module, prompts, model, bound commit and targets are the same. The main step's preflight reads the GEN_API7 pilot's hand-back (S_GEN_API7_PILOT_V2_HANDBACK.json, session GEN_API7_PILOT, cards 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604) with the D-1085 pilot conditions unchanged. No new pilot is run.
- Position 10 joins position 7 as "provider-refused, not generated", never selected again. Main selects positions 11 to 18 of v2dev_1 in recorded seed order: 6 target cards plus 2 spares, all 8 digested before any reply.
- In-run abandonment: the cards are worked in order. A card is abandoned at its first call refused on all 4 sends (stop_reason refusal on every send; never a validator failure or another error). An abandoned card is named "provider-refused, not generated", enters no figure, and its sends stay booked against the 2.00 USD cap; the run moves on to the next selected card. The run is complete when 6 cards are finished (a spare not needed is not started). It stops, not a measurement, at the third abandonment (ABANDON_STOP 3), when the cards run out before 6 are finished, or at any ceiling of the GEN_API7 file.
- (b) reads x of 6 finished cards, target 3 of 6 unchanged. Strict (b), reported beside it and never gating, reads x of (6 + cards abandoned in the run + 2 for positions 7 and 10). (a), (c) and (d) read over the finished cards only.
- Runner only: external/s05/GEN_API8 is a copy of external/s05/GEN_API7 (never edited) with the positions, the abandonment rule, the reading above, and the card position added to each send-log row. Unchanged: cap 2.00 USD, deadline 7145 s, REFUSAL_RESENDS 3, exhausted_stop 4 (with ABANDON_STOP 3 it can no longer be reached first), refusal_stop 100, LATEST_START, the module, bound commit, prompts, model and the readings of D-1085.
- A stop on the cap is F3 of the GEN_API7 file: stop for the night; a higher cap is the operator's.
- The deadline stays 7145 s, planned on 6 cards. A card abandoned late has already spent its calls, and each abandonment adds 4 refused sends, so with spares in use a deadline stop is more likely than in GEN_API7; it is a stop, not a measurement. The runner's fill_check docstring says the plan figure stays the 6-card one because an abandoned card stops at its first refused call; that reasoning is wrong for a late abandonment and is corrected here, not in the bound runner.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## One step
- Main: 6 items from positions 11 to 18 (2 spares), cap 2.00 USD, never exceeded. Expected about 1.2 to 1.7 USD (the GEN_API7 pilot cost about 0.00107 USD per planned field; abandoned cards add their sends). It stands on the GEN_API7 pilot, which did not miss.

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

### How each target read on 2 items, for the GEN_API7 pilot (D-1085, carried; the record this main step stands on)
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
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, REFUSAL_RESENDS, exhausted_stop, refusal_stop, and the targets (a) to (f). The batch minimum of 16 is sized for 24 items and is not assessed on 2 or 6. For these items no prompt or threshold is changed using these replies (pilot or main), nor using the stopped GEN_API4, GEN_API5, GEN_API6 and GEN_API7 main replies. No pooled figure across GEN_API2, GEN_API4 to GEN_API7 and this step is assessed, except that the main step stands on the GEN_API7 pilot as stated.

## Recorded only (no target)
provider_refusals (refused sends), refusal_resends, exhausted_calls, calls with at least one refused send by kind, the per-call log; example_copy, at_allowance and parse_loss counts; retries that replaced a filled version (expected 0); refresh calls; rewritten-pass calls; calls by kind; retries by kind, tokens, five-word copies, the class mix of the cards; the largest prompt token count against the 3,500 limit. No M10, M4, red-line or kappa figure is drawn from these items.

## Cards
- Pilot (GEN_API7, done): positions 8 and 9 of v2dev_1 in recorded seed order. Main: positions 11 to 18 (6 plus 2 spares). Positions 7 and 10 are skipped (provider-refused, not generated). Taken by a select step from the existing 48-card folder. No new draw. The 48-card folder digest, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351. The first six cards' digest, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea, is pinned so that cards 7 to 14 are disjoint from the first 6.
- Pilot cards (positions 8 and 9), from role S's GEN_API7 select of 29 Nov 2026 before any reply of this try (S_GENAPI7_SELECT.json; select schema gen-api7-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7): cards digest, SHA-256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604; 3 conditional slots, 0 earlier-text slots, 185 planned fields; key status 7 decidable and 4 cannot tell; skipped card 7's digest, SHA-256 c6ae3b8d2d51e356b6b4c58a4d8efec8f26e5912eaedd0a3583fe1f2bf072e6d (recorded, not pinned); the folder digest and the first six cards' digest as pinned above (both equal).
- Main cards (positions 11 to 18, 6 to finish and 2 spares), from role S's GEN_API8 main select of 29 Nov 2026, before any reply (S_GENAPI8_MAIN_SELECT.json; select schema gen-api8-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7; head equal to the bound commit, clone clean; select checked that positions 8 and 9 are the pilot's cards, pilot_cards_sha256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604): cards digest over all 8, SHA-256 ff4056f6c60eb5d3390a21c3e8cc2381a791bc87ab6d535b828540fabb9b1dbc; 12 conditional slots, 49 earlier-text slots, 1195 planned fields over the 8; key status 53 decidable and 9 cannot tell; positions 7 and 10 skipped, each card's digest recorded in the select summary (skipped_sha256_by_position, not pinned; card 7's is c6ae3b8d2d51e356b6b4c58a4d8efec8f26e5912eaedd0a3583fe1f2bf072e6d); the folder digest and the first six cards' digest as pinned above (both equal).

## Run day, approval and time
- Approval: the operator's standing approval of D-1081 (undated, up to 80 USD in total), with each run's own heading written by the lead (D-1088: without asking him, within his limits). Before this try the API total is about 14.3 of 80 USD. Main heading figure 2,00 dolar.
- Deadline mechanics as in the GEN_API4 file: for the 6-item main step deadline_seconds 7145 (spares and abandoned cards inside it); call_margin_seconds 60 in both.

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
- Runner files, LF SHA-256 (the files the rented suite ran, snapshot runner_snapshots/20261129i):
- Runner external/s05/GEN_API8/launch.py: 173febbaa0069a724d810b46e8d78aea214f937592a5251560b5c8f223d0cf8d
- Lead steps external/s05/GEN_API8/lead_steps.py: 0ef9faf231ca2d0908dfb9ae23c0a45ccebac85de6a5d35a5c96051611d3bf62
- Run values external/s05/GEN_API8/run_values.json (step main; filled by the lead on the run day; template 6d3608a6c7349191e115df562c7e94751061b7c55bc2f4429099cadd8c28f337)
- Other GEN_API8 files: close_killed.py f81cfff5ab7e88891f0d7d7c60f181901febd8191283e6bcde22c9c84f5df086; fill_check.py f4588c68e3fee3adec629bafb72c89d4fb1ed689e7a9373107bb54eef3080874; test_launch.py b307ecbbe365329c56ded55f09b95296b39720d6a36bcfe01840e69fbd32dd6c; test_close_killed.py 0838ad461b8c7282a4bd0ed0197e3e634223e6157b1e1a198f252dc66f53b0bb; test_fill_check.py 4ffd236d0174bcf62fcb15ca6bb0dfdf08558f65a8cc986a717de00ab2c6c36f; README.txt 11a1c9afd5b698e3d0f9f2d195e8d4285bdc322415bd11bd7c3cdccfe42df8a8.
- Test totals: rented Linux suite at b7febf48 on this runner (shimmer-loop-suite-genapi8-20261129t021058, 0.2795 USD): test_launch.py PASS 359 of 359 (main 358 of 358; the pilot set is refused by this runner); test_close_killed.py exits 1 there for the known laptop-path reason and gives PASS 343 of 343 on the laptop; test_fill_check.py PASS 75 of 75 on the laptop.
- Review: one blind Opus review of the GEN_API8 diff against GEN_API7 gave RUN-OK on the code (no abandoned card reaching assemble or a figure, refusal never confused with a validator failure, one running spend total across the card switch, the third abandonment reached before exhausted_stop 4, the finished, abandoned and not-started lists, the GEN_API7 pilot gate unchanged, each new proof able to fail) and one wording note on the fill_check docstring's deadline reasoning, answered under What changed.
- GEN_API4's to GEN_API7's files are never edited; their LF hashes are recorded before and checked after the GEN_API8 copy is made.

## Labelling of these items (a later step, D-1032)
As in the 27 Nov file: no labelling in this step.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference. Development only, never the final test. Cards 7 and 10 are skipped and further cards may be abandoned in the run, so the items are those the provider let through (a selection on the cards, not only on the outputs); the stopped replies are read into nothing. A resent call's figures are of the outputs the provider's classifier let through.
