# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, the pilot tried a third time after two provider-refusal stops, with refused calls sent again, pilot of 2 items then main of 6 (GEN_API6, 29 November 2026)

Status: FINAL (29 Nov 2026, lead). Written after the GEN_API5 pilot stopped at its refusal ceiling and before any reply of this try exists. Its fill-ins were filled after the runner suites, the review and role S's selects. Nothing in a target, a cap or a rule changes after a reply of this try exists. A later change is a new dated file.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_GENAPI5_20261129.md (FINAL, the record of the stopped GEN_API5 pilot), nor docs/loop/stages/GEN_API_V2_PREREG_GENAPI4_20261128.md, nor any earlier file. Its text is the GEN_API5 file's, carried word for word except where a section says what changed. Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model (D-1040) and its labelling section. The 18:41 amendment of 27 Nov (a miss that goes to "the operator" goes to Fable and two blind Opus agents) is replaced on this route by D-1088: one Fable plan decides; when a paid try stops, the cause is counted unpaid, one Fable writes the shortest fix, the fix is built and the try restarts under its own heading line, within the operator's money limits.

Decision ids: D-1011, D-1013, D-1019, D-1020, D-1021, D-1022 (as in the 27 Nov file), D-1078 (the GEN_API2 counts, background only), D-1079 (the operator's choice of a new try and the waiver), D-1080 (the plan, the pilot), D-1081 (the standing approval), D-1082 (the remedies), D-1084 (the latest-start rule lifted), D-1085 (the pilot readings), D-1086 (the module landed after a rented subset check), D-1088 (the operator's word of 29 Nov 00:31 and 00:33: one Fable, fix and retry).

## What is known, stated plainly
- The GEN_API4 pilot (29 Nov 2026 00:21 to 00:23) stopped on one provider refusal (stop_reason "refusal") on its 29th call, on card 7: 29 calls, 0.0866 USD, not a measurement.
- The GEN_API5 pilot (29 Nov 2026 02:22:58 to 02:26), in which a refusal blanked its call, stopped at its ceiling of 4 refusals: 43 calls, 0.1596 USD, 0 of 2 items, all on card 7, not a measurement. Role S's counts by fixed tests: the refused calls were ordinals 23 (an article call refused before any text, "reply not readable: refusal") and 25, 28 and 43 (statement replies cut mid-line, no closing full stop); GEN_API4's 29 was also a statement reply cut mid-line. No reply holds a decline phrase. GEN_API2 made 145 statement calls with no refusal, with the same statement template in substance. So the refusals come from the provider cutting some outputs on card 7 (Fable's reading: the card's subject, a classifier on the output side), not from the template as such.
- About 5 refusals in 72 calls on card 7 tonight; none on other cards so far (card 8 and cards 9 to 14 hold no reply).
- The first try (GEN_API2, 6 items) did not assemble enough items. The D-1078 counts are background and set no target.
- The prompt changes (C1 to C6, K1 to K5) and the remedies (R1 to R3) were fitted to the failures of GEN_API2. Only new replies test them. The 72 stopped replies on card 7 are read into no figure and change no prompt or threshold.
- A pass does not open the 18-item step, which needs its own line.

## What changed against the GEN_API5 file (fixed before any reply of this try)
- Runner only: external/s05/GEN_API6 is a copy of external/s05/GEN_API5 (never edited). One behaviour change: a refused send is sent again, up to REFUSAL_RESENDS 3 more sends of the same prompt. Each send goes through the generator as any call: booked at its cost, checked against the cap before it is sent, checked against the deadline, and written as its own reply record. A refused send is thrown away whole and never read. The first send that is not refused is the call's reply and, for (a), its first writing. If all four sends are refused, the call is blanked as in GEN_API5, so the module's one retry per field asks again, and a field still blank after its retry fails as any field does.
- Ceilings, either of which ends the run as a stop, not a measurement: exhausted_stop (calls refused on all four sends) pilot 2, main 4; refusal_stop (refused sends in total, a money backstop) pilot 40, main 100.
- A per-call log row is written after every send (ordinal, the module's call number, call kind, send number, stop reason, ok, output tokens, the reply record's call id; no text), also on a stop or a failed send, so a stopped run can say which calls were refused. Resends count against the same deadline (deadline_seconds 2422 for the pilot and 7145 for the main step were sized with no resends); a deadline reached through resends ends the run as a stop, never as a breach.
- How the targets read: a call answered on a resend is read from its first unrefused send; that is a filter on which outputs survive, stated here as a limit (the provider's classifier decides which outputs are cut, and the figures are of the outputs it let through). A call blanked after four refused sends is a first-pass miss for (a), an empty first revision is outside the band for (c), and an item with a field still blank after its retry is not assembled, which counts against (b). A refused call's fields get the module's one retry per field and no more.
- No module change: the bound commit and the seven bound files are those of the GEN_API4 and GEN_API5 files. Prompts, model, bands, retries_per_field, the targets, the caps and the readings of D-1085 are unchanged.
- Same cards: the pilot takes positions 7 and 8 again and the main step positions 9 to 14 (the card that drew the refusals is not swapped out). This departs from D-1080 O3 ("new items" after a stop), as the GEN_API5 file states; card 7 holds 72 stopped replies read into nothing.
- Fallbacks fixed now (Fable, D-1088), so the loop does not stop again for a choice: F1, if exhausted_stop ends the run on card 7 only, a new runner with the pilot at positions 8 and 9 and the main step at 10 to 15, card 7 named "provider-refused, not generated" with a strict (b) counting it as not assembled reported beside the figure; F2, if exhaustion spreads over cards and the per-call log shows cuts at one label or one call kind, a reworded clause of config/neg_synth_small_calls_v2.json at a new bound commit with its rented subset check; F3, if exhaustion has no pattern or the cap stops the run, stop for the night: a model change or a higher pilot cap is the operator's.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## Two steps
- Pilot: 2 items, positions 7 and 8 of v2dev_1 in recorded order, cap 0.50 USD, never exceeded. Expected about 0.40 USD.
- Main: 6 items, positions 9 to 14, cap 2.00 USD. It runs only if the pilot does not miss, straight after it, also at night (D-1084, D-1088). Expected about 1.2 to 1.7 USD.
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
As in the GEN_API4 file, word for word, with the refusal and resend reading above. The arithmetic is that of the GEN_API6 runner (its launch.py, recorded under Bound files). A field's first pass is its first writing judged by reply_problems, with the slot-of-five definition of (a) kept word for word; the retry is the one retry per field the settings allow; (d) is read by conditional_accepted, which reads only the final reply of the slot. A refresh or a rewritten pass is a new first writing with at most one retry after it, counted in (a) as the GEN_API4 file says. If the cards of a step hold no conditional slot, (d) is "not assessable" for that step. It is never read as met.

## Targets (the 27 Nov values, none lowered; reported beside each figure, never as passed or met)
- (a) Field first pass: at least 0.80, with the same slot-of-five definition.
- (b) Items assembled: at least 3 of 6 on the main step.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry, read as in the GEN_API4 file.
- (e) Cost: a cap of 0.50 USD for the pilot and 2.00 USD for the main step, enforced in-process, never exceeded, may only be lowered, within the operator's 80 USD total for paid Claude API tries (D-1081, provider side; read fresh from the spend store before the call).

### How each target reads on 2 items, for the pilot (D-1085, carried)
- (a) at least 0.80 over the 2 items' fields, same definition.
- (b) both items assembled (2 of 2). One item assembled is a miss of (b) in the pilot.
- (c) at least 0.90 of the pilot's first revision calls inside the band, computed exactly, not rounded.
- (d) read on the conditional slots of positions 7 and 8 only (2 such slots by the GEN_API4 select); "not assessable" is neither a pass nor a miss and does not block the main run.
- (e) 0.50 USD, never exceeded; a cap stop is a loss and not a measurement.
- A pilot miss on any of (a) to (d) means no main run and holds the route; under D-1088 one Fable plans the next step. Only a miss of (a) or (b) in the main run ends the route under (f).

## (f) Stop line, for this try
- A miss on (a) or (b) in the main run ends the Claude generator route for this beta. Only the operator's own new line changes that.
- A miss on (c) or (d) alone holds the route; one Fable plans the next step (D-1088).
- A stop of any kind (either refusal ceiling, the cap, the deadline, an unresolvable or deprecated model, a dead run, an error) is not a measurement: no figure is read from it. Under D-1088 the cause is counted unpaid, one Fable writes the shortest fix, and the next try is a new dated file with its own heading line, within the 80 USD total and the step caps.
- A pass of the main step does not open the 18-item step. That has its own line.

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, REFUSAL_RESENDS, exhausted_stop, refusal_stop, and the targets (a) to (f). The batch minimum of 16 is sized for 24 items and is not assessed on 2 or 6. For these items no prompt or threshold is changed using these replies (pilot or main), nor using the 72 stopped GEN_API4 and GEN_API5 replies. No pooled figure across GEN_API2, GEN_API4, GEN_API5 and these steps is assessed.

## Recorded only (no target)
provider_refusals (refused sends), refusal_resends, exhausted_calls, calls with at least one refused send by kind, the per-call log; example_copy, at_allowance and parse_loss counts; retries that replaced a filled version (expected 0); refresh calls; rewritten-pass calls; calls by kind; retries by kind, tokens, five-word copies, the class mix of the cards; the largest prompt token count against the 3,500 limit. No M10, M4, red-line or kappa figure is drawn from these items.

## Cards
- Pilot: positions 7 and 8 of v2dev_1 in recorded seed order. Main: positions 9 to 14. Taken by a select step from the existing 48-card folder. No new draw. The 48-card folder digest, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351. The first six cards' digest, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea, is pinned so that cards 7 to 14 are disjoint from the first 6.
- Pilot cards (positions 7 and 8), from role S's GEN_API6 select of 29 Nov 2026 before any reply of this try (S_GENAPI6_SELECT.json; select schema gen-api6-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7): cards digest, SHA-256 10ccc178fc58d86fa73e445df9c87bd3d47e6580f082f7dbec1222a8a1a167cd, equal to the GEN_API4 and GEN_API5 selects'; 2 conditional slots, 8 earlier-text slots, 417 planned fields; key status 12 decidable and 3 cannot tell; the folder digest and the first six cards' digest as pinned above (both equal).
- Main cards (positions 9 to 14), from the same GEN_API6 session, before any reply (select checked that positions 7 and 8 are the pilot's cards, pilot_cards_sha256 10ccc178fc58d86fa73e445df9c87bd3d47e6580f082f7dbec1222a8a1a167cd): cards digest, SHA-256 9f8812760142c3599fce915fbac08fff54f62b45344e66560521dbc3bdebafd5, equal to the earlier main selects'; 8 conditional slots, 34 earlier-text slots, 1121 planned fields; key status 45 decidable and 5 cannot tell; the folder digest and the first six cards' digest as pinned above (both equal).

## Run day, approval and time
- Approval: the operator's standing approval of D-1081 (undated, up to 80 USD in total), with each run's own heading written by the lead (D-1088: without asking him, within his limits). Before this try the API total is about 13.5 of 80 USD. Pilot heading figure 0,50 dolar; main 2,00 dolar.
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
- Runner files, LF SHA-256 (the files the rented suite ran, snapshot runner_snapshots/20261129g):
- Runner external/s05/GEN_API6/launch.py: 54b7fe3a2b624e8b53bba79646c83f5de7bc762beab9d72aba7ad6814efd2418
- Lead steps external/s05/GEN_API6/lead_steps.py: 5e6a4eb8058d4fd703185b730f513cf504af12baf4c54e3734b11858610b875a
- Run values external/s05/GEN_API6/run_values.json (step pilot; filled by the lead on the run day, its keys and template values as the README states)
- Other GEN_API6 files: close_killed.py 66ff01bc22d6dcb2f4483564b5945323adcdbbceb54c162886ca472b441de215; fill_check.py 5cdf5d48a4aada64ba9d4a991bdcbdc525973dbb2db33461e1a87b8c5a05f269; test_launch.py 0fba5038fdfd40cf4c325b0b2cd0a943be3ce3cc58c6111041a878c57eac4e66; test_close_killed.py ee6b13abc3c1d1680a4be5f87282a8f8a9649ad2642ac4debae2afd461d45db0; test_fill_check.py f39a8228268ece677a5fd7a2eed88d6797ede0f9cca2af8a64ed3211a0d36d0a; README.txt 696e7b25180c0ed7471bdccc41386f3eff484b4ff056a1ae1ad27e79dcd7eb4a; run_values_main.json 1390925caf5215b9f1a1bf1c87a8501fe1172a1e0da0d74b75c62dc5a82e8f0e (its template as the suite ran it; its run-day keys are filled by the lead).
- Test totals: rented Linux suite at b7febf48 on this runner (shimmer-loop-suite-genapi6-20261129t000115): test_launch.py PASS 664 of 664 (pilot 321 of 321, main 342 of 342); test_close_killed.py exits 1 there for the known laptop-path reason and gives PASS 261 of 261 on the laptop; test_fill_check.py PASS 74 of 74 on the laptop. An earlier rented suite on the pre-review files passed the pilot 316 of 316 and crashed in the main step because it ran across midnight UTC and the test fixture read today's date twice; a fixture date fix exists (test_launch.py cf140f9a, not yet run) and is not part of this file's bound runner.
- Review: one blind Opus review of the GEN_API6 diff gave RUN-OK for the runner (cap, deadline, no refused text reaching the module, the recording-only Run.ask wrap, both ceilings, the send log, the renames) and asked for one recorded-count fix in launch.py (a resend the cap stopped was counted) and three stronger proofs in test_launch.py (a sentinel for refused text, the wrap's kinds and its restoring, the send log on a failed send and a cap stop); all were made before the suite whose totals are given here.
- GEN_API4's and GEN_API5's files are never edited; their LF hashes are recorded before and checked after the GEN_API6 copy is made.

## Labelling of these items (a later step, D-1032)
As in the 27 Nov file: no labelling in this step.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference. Development only, never the final test. The same cards are used after two stopped tries; the stopped replies are read into nothing. A resent call's figures are of the outputs the provider's classifier let through.
