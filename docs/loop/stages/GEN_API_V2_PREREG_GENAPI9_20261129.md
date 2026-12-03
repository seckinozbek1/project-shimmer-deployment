# Pre-registration: Claude API generation on sampler v2 cards, v2dev_1, the 18-item step on positions 17 to 38 with 4 spare cards and provider-refused cards abandoned in the run, standing on the GEN_API7 pilot (GEN_API9, 29 November 2026)

Status: FINAL (29 Nov 2026, lead). Written after the GEN_API8 main step completed and before any reply of this try exists. Its fill-ins were filled after the runner suites, the review and role S's select. Nothing in a target, a cap or a rule changes after a reply of this try exists. A later change is a new dated file.

It edits neither docs/loop/stages/GEN_API_V2_PREREG_GENAPI8_20261129.md (FINAL, the record of the GEN_API8 main step), nor the GEN_API7 to GEN_API4 files, nor any earlier file. Its text is the GEN_API8 file's, carried word for word except where a section says what changed. Where this file says nothing new, the 27 Nov file's text applies as written, including its threat model (D-1040) and its labelling section. The 18:41 amendment of 27 Nov (a miss that goes to "the operator" goes to Fable and two blind Opus agents) is replaced on this route by D-1088: one Fable plan decides; when a paid try stops, the cause is counted unpaid, one Fable writes the shortest fix, the fix is built and the try restarts under its own heading line, within the operator's money limits.

Decision ids: D-1011, D-1013, D-1019, D-1020, D-1021, D-1022 (as in the 27 Nov file), D-1078 (the GEN_API2 counts, background only), D-1079 (the operator's choice of a new try and the waiver), D-1080 (the plan, the pilot), D-1081 (the standing approval), D-1082 (the remedies), D-1084 (the latest-start rule lifted), D-1085 (the pilot readings), D-1086 (the module landed after a rented subset check), D-1088 (the operator's word of 29 Nov 00:31 and 00:33: one Fable, fix and retry).

## What is known, stated plainly
- Tonight's tries are recorded in the GEN_API4 to GEN_API8 files: card 7 stopped three pilots and card 10 the GEN_API7 main step (stops, not measurements); both are "provider-refused, not generated".
- The GEN_API7 pilot (positions 8 and 9) completed 2 of 2 with no miss; it is the pilot this step stands on.
- The GEN_API8 main step (29 Nov 2026 05:26:35 to 05:51:05, positions 11 to 16 finished, 17 and 18 not started, none abandoned) completed: 286 calls, 1.1664 USD; (a) 965 of 973 = 0.9918, (b) 5 of 6 assembled (strict 5 of 8), (c) 47 of 47, (d) 7 of 7. These figures are background and set no target here.
- The 18-item step is started under D-1089 (the operator's D-1081 standing approval with its step cap of 18 items and 20 USD, applied by the supervisor under his 22:23 rule, and one Fable plan). This is a development continuation, not the 24-item step of D-1073 O3.
- The prompt changes (C1 to C6, K1 to K5) and the remedies (R1 to R3) were fitted to the failures of GEN_API2. Only new replies test them.

## What changed against the GEN_API8 file (fixed before any reply of this try)
- 18 cards to finish instead of 6: positions 17 to 38 of v2dev_1 in recorded seed order, 18 target cards plus 4 spares (2 of the 16 cards tried so far were refused), all 22 digested before any reply. Positions 1 to 16 are never selected (1 to 6 GEN_API2's, 7 and 10 skipped, 8 and 9 the GEN_API7 pilot's, 11 to 16 GEN_API8's finished cards, their digest recorded in the select summary). Positions 17 and 18 were selected by GEN_API8 as spares but never started and hold no reply.
- In-run abandonment as in the GEN_API8 file, with ABANDON_STOP 5 (the fifth abandonment stops the run, not a measurement) and exhausted_stop 6 (raised so the abandonment stop always comes first, since each exhausted call abandons its card). refusal_stop 100 and REFUSAL_RESENDS 3 unchanged.
- (b) reads x of 18 finished cards, target at least 9 of 18 (the 27 Nov design's half, as in the GEN_API3 file); strict (b), reported beside it and never gating, reads x of (18 + cards abandoned in the run + 2 for positions 7 and 10). (a), (c) and (d) read over the finished cards only.
- Cap 8.00 USD for this step (inside the operator's 20 USD step cap for 18 items; estimate 3.5 to 4.5 USD from GEN_API8's 0.194 USD per card, abandoned cards included). deadline_seconds 21315 (18 x 123 x 9.6 + 60 = 21314.4); a card abandoned late has already spent its calls, so a deadline stop is more likely with spares in use, and it is a stop, not a measurement.
- Runner only: external/s05/GEN_API9 is a copy of external/s05/GEN_API8 (never edited) with the counts, positions, ceilings, cap and deadline above. The module, bound commit, prompts, model, the GEN_API7 pilot gate and the readings of D-1085 are unchanged.
- A stop on the cap is F3 of the GEN_API7 file: stop; a higher cap is the operator's.

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Mode and sampler: as in the 27 Nov file. Sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option), small calls, set v2dev_1, development only, laptop only (a paid API step in the cloud-reference pattern). The step includes the conditional_offer and earlier_text calls and the separate revision call with k = 4 + round(mid x (N - 4)). The key is loaded in-process and never printed, logged or recorded.

## One step
- Main: 18 items from positions 17 to 38 (4 spares), cap 8.00 USD, never exceeded. Expected about 3.5 to 4.5 USD. It stands on the GEN_API7 pilot.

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
- (b) Items assembled: at least 9 of 18 on this step.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry, read as in the GEN_API4 file.
- (e) Cost: a cap of 0.50 USD for the pilot and 8.00 USD for the main step, enforced in-process, never exceeded, may only be lowered, within the operator's 80 USD total for paid Claude API tries (D-1081, provider side; read fresh from the spend store before the call).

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
- No pooled figure across GEN_API8 and this step is assessed. The 24-item step of D-1073 O3 is not opened by this.

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, REFUSAL_RESENDS, exhausted_stop, refusal_stop, and the targets (a) to (f). The batch minimum of 16 is sized for 24 items and is not assessed on 2 or 6. For these items no prompt or threshold is changed using these replies (pilot or main), nor using the stopped GEN_API4, GEN_API5, GEN_API6 and GEN_API7 main replies. No pooled figure across GEN_API2, GEN_API4 to GEN_API7 and this step is assessed, except that the main step stands on the GEN_API7 pilot as stated.

## Recorded only (no target)
provider_refusals (refused sends), refusal_resends, exhausted_calls, calls with at least one refused send by kind, the per-call log; example_copy, at_allowance and parse_loss counts; retries that replaced a filled version (expected 0); refresh calls; rewritten-pass calls; calls by kind; retries by kind, tokens, five-word copies, the class mix of the cards; the largest prompt token count against the 3,500 limit. No M10, M4, red-line or kappa figure is drawn from these items.

## Cards
- Pilot (GEN_API7, done): positions 8 and 9 of v2dev_1 in recorded seed order. This step: positions 17 to 38 (18 plus 4 spares). Positions 7 and 10 are skipped (provider-refused, not generated); 11 to 16 are GEN_API8's.
- Pilot cards (positions 8 and 9), from role S's GEN_API7 select of 29 Nov 2026 before any reply of this try (S_GENAPI7_SELECT.json; select schema gen-api7-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7): cards digest, SHA-256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604; 3 conditional slots, 0 earlier-text slots, 185 planned fields; key status 7 decidable and 4 cannot tell; skipped card 7's digest, SHA-256 c6ae3b8d2d51e356b6b4c58a4d8efec8f26e5912eaedd0a3583fe1f2bf072e6d (recorded, not pinned); the folder digest and the first six cards' digest as pinned above (both equal).
- Cards (positions 17 to 38, 18 to finish and 4 spares), from role S's GEN_API9 select of 29 Nov 2026, before any reply (S_GENAPI9_MAIN_SELECT.json; select schema gen-api9-v2-select-v1, set v2dev_1, commit b7febf482866c34be40252ba5dcc931d49744ec7; head equal to the bound commit, clone clean; select checked that positions 8 and 9 are the pilot's cards, pilot_cards_sha256 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604): cards digest over all 22, SHA-256 5a5e6009086df5bf527c48624f819a6eb35bf71ec514e76b105ae7c715da6d7b; 26 conditional slots, 99 earlier-text slots, 2915 planned fields over the 22; key status 121 decidable and 24 cannot tell; positions 11 to 16 (GEN_API8's finished cards) digest 7e3b6b2e14d5cfb433b74385eaf209f768f71fd74f609e3d8211ae41a70ce1bd, recorded and filled as earlier_main_cards_sha256; positions 7 and 10 skipped; the folder digest and the first six cards' digest as pinned above (both equal).

## Run day, approval and time
- Approval: the operator's standing approval of D-1081 (undated, up to 80 USD in total), with each run's own heading written by the lead (D-1088: without asking him, within his limits). Before this try the API total is about 15.5 of 80 USD. Heading figure 8,00 dolar. Source of the start: D-1089.
- Deadline mechanics as in the GEN_API4 file: for this 18-item step deadline_seconds 21315 (spares and abandoned cards inside it); call_margin_seconds 60 in both.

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
- Runner files, LF SHA-256 (the files the rented suite ran, snapshot runner_snapshots/20261129j):
- Runner external/s05/GEN_API9/launch.py: dd90c2cd5767bf3a1a7abf2e8cd6344dbe094f33ed3b144fd6ef494e1ec47372
- Lead steps external/s05/GEN_API9/lead_steps.py: 6a91f5ecc3e639a74849bc5025d12a4e0c66876852dd1996cf9befdeff498c3b
- Run values external/s05/GEN_API9/run_values.json (step main; filled by the lead on the run day; template b8c1897845b704697f87cf24708a186c44deda0ecc682de3994fb476377f791a)
- Other GEN_API9 files: close_killed.py a48902acfe17a70aa377b00deceaa43aad51d089c6f1ca99ffc79ded3f532076; fill_check.py 54d7eb71e2d5f48bbe85c8a41ed3c670fd38794fcf211ae2eef6423286140ef1; test_launch.py 3497e140bb596e656317b06b395099ba1d5051cbe23ad9b237cbd70cb9912321; test_close_killed.py e966d40e183f241f18cdcc6bc459002deba52c2f42144e50a1a6cdd7f494375b; test_fill_check.py a536ca176fd2ff6841280f90bbfc422befdb0359758118424e9d5c7223a05c07; README.txt 5b3f6d7c7a323bbab9c428be7b0cd299e23d0d24d63fe49769f1eb1d7e329925.
- Test totals: rented Linux suite at b7febf48 on this runner (shimmer-loop-suite-genapi9-20261129t035828, 0.301 USD): test_launch.py PASS 372 of 372 (main 371 of 371); test_close_killed.py exits 1 there for the known laptop-path reason and gives PASS 343 of 343 on the laptop; test_fill_check.py PASS 75 of 75 on the laptop.
- Review: one blind Sonnet review of the GEN_API9 diff against GEN_API8 gave RUN-OK (the 17-to-38 and 11-to-16 slices, the earlier_main_cards_sha256 checks, the fifth abandonment always reached before exhausted_stop 6, the cap regex reading 8.00, the deadline arithmetic, each new proof able to fail, no functional GEN_API8 name left).
- GEN_API4's to GEN_API8's files are never edited; their LF hashes are recorded before and checked after the GEN_API9 copy is made.

## Labelling of these items (a later step, D-1032)
As in the 27 Nov file: no labelling in this step.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference. Development only, never the final test. Cards 7 and 10 are skipped and further cards may be abandoned in the run, so the items are those the provider let through (a selection on the cards, not only on the outputs); the stopped replies are read into nothing. A resent call's figures are of the outputs the provider's classifier let through.
