# Pre-registration: Claude API generation of the beta validation set v2val_1 (40 items, 10 per party structure) in two parallel halves, GEN_API11, step b3: 6 items on positions 69 to 76 with 2 spare cards (30 November 2026)

Status: FINAL (30 Nov 2026, lead; wave 3 of GEN_API11, written after the selects of A3 and B3 and before any reply of positions 61 to 76; replies of waves 1 and 2 exist). This is the FINAL of step b3, at docs/loop/stages/GEN_API_V2_PREREG_GENAPI11_VAL_B3_20261130.md, the path run_values_b3.json prereg_rel names. Its fill-ins were filled from role S's select hand-backs (the wave 2 finish hand-back S_V2VAL1_FINISH_B2.json, through kept_ids.py, for the counts of waves 1 and 2), the run values, the bound commit, the rented suite and the spend store. The two files of wave 3 (a3 and b3) go in one commit. Nothing in a target, a cap or a rule changes after a reply of v2val_1 exists. It edits
no earlier file. Where it says nothing new, the GEN_API10 pilot step 1 file (FINAL f09f0f0b,
GEN_API_V2_PREREG_GENAPI10_PILOT_STEP1_20261129.md) applies word for word: generator, mode, sampler, first reply and
retry, declared choices, targets (a) to (d), (f) stop line, fixed-now list, recorded-only list, threat model.

Decision ids: D-1011, D-1013, D-1019 to D-1022, D-1079 to D-1082, D-1085, D-1088, D-1090 (sizes 40 + 24), D-1092, D-1109
(v2val_1 strata 10 x 4, drawn 80, offset 41000), D-1105, D-1108 (draw and generate now; the reorder of
NEG_SCALE_AND_BAR_DATED_20261129.md section 9 steps 5 and 6). The start: D-1108 under the D-1081 standing approval
and D-1088.

## 1. Purpose and the one-look rule (D-1108)
v2val_1 is the beta's one validation set. Until the development bar is written into
docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md (committed, SHA-256 recorded), no system (Shimmer, B1, the cloud
arm) runs on a v2val_1 item, and the lead reads no v2val_1 key, label or figure. Generation, Python validation,
assembly, the free rule-ceiling and floor counts on the cards and labelling proceed under their own
pre-registrations; their item-level figures stay in role S's sealed folder (S\sealed_v2val_1) with only SHA-256 values
going to the lead. The route figures (a) to (d) describe the generator, not an item's answer. The runner hands the lead only pass or
fail per target and the stop line (launch.py measure); the figures themselves stay in the sealed measure and are not
read by the lead before the bar.

## 2. The set rule, fixed before any generation
1. Draw: once, by GEN_API11 step A1's select, with the bound draw command at the bound commit (config/neg_synth_v2.json
   with the D-1092 strata), from role S's one seed base, seeds base + 41000 + i for i below 80; each seed inside its
   stratum ((seed // 2) modulo 4 in the scorer's order two_singles, teams, one_vs_coalition, three_or_more), so any 8
   consecutive seeds hold 2 of each. The folder digest and per-structure card counts are pinned here at A1's FINAL.
2. Kept items (proposed, plan D1, needs a dated decision since config split.rule names the labeller too): per
   structure, the first 10 ASSEMBLED items in recorded seed order. A structure never borrows from another. A card
   abandoned (provider-refused), not assembled, or never started is an unused draw, counted and listed by position,
   not a random loss, and never swapped in out of seed order. The labeller's kept rule (compare_labels against the
   card, GEN_API_V2_LABEL_PREREG_PILOT24 section 4) is computed by role S and recorded beside, sealed; it does not
   change the kept 40. This follows the pilot (its 24 assembled positions) and D-1103 (the 22 assembled dev positions).
3. Positions are generated as a seed-order prefix: each wave starts after the last position of the wave before, so a
   kept item is final as soon as its wave has assembled (no later wave can put an earlier item before it). Overflow
   items (assembled beyond 10 in a structure) are counted, not labelled, not used.
4. Shortfall: after position 80 (or the folder's last card) a structure under 10 is reported short, per structure;
   the set is then below 40 and is reported as such, never filled from another set or a new draw. A structure under 5
   items cannot be read for the per-structure bar (D-715, MIN_ITEMS_PER_STRUCTURE 5); stated, nothing lowered.
5. Regeneration only by NEG_SCALE section 8 (undecidable share above 0.25 on the kept set: a fresh draw of the whole
   set under a new dated decision, its seed and reason recorded before any arm is read).

## 3. Steps, two halves in parallel (plan, fixed before any reply)
Half A and half B are two role S sessions with their own launch, work and hand-back folders
(_xfer\lead_to_S\gen\GEN_API11_VAL_<STEP>, S\GEN_API11_VAL_<STEP>\work, _xfer\S_to_lead\GEN_API11_VAL_A or _B). Both
use the one clone S\trees\GEN_API4_PILOT\wt at the bound commit, read only.

| Wave | Step | Positions | count | spares | abandon_stop | exhausted_stop | cap_usd | deadline_seconds | runs when |
|------|------|-----------|-------|--------|--------------|----------------|---------|------------------|-----------|
| 1 | a1 | 1 to 22 | 18 | 4 | 5 | 6 | 4.99 | 21315 | first |
| 1 | b1 | 23 to 44 | 18 | 4 | 5 | 6 | 4.99 | 21315 | beside a1 |
| 2 | a2 | 45 to 52 | 6 | 2 | 3 | 4 | 2.00 | 7145 | a structure under 10 kept after wave 1 |
| 2 | b2 | 53 to 60 | 6 | 2 | 3 | 4 | 2.00 | 7145 | beside a2 |
| 3 | a3 | 61 to 68 | 6 | 2 | 3 | 4 | 2.00 | 7145 | a structure under 10 after wave 2 |
| 3 | b3 | 69 to 76 | 6 | 2 | 3 | 4 | 2.00 | 7145 | beside a3 |
| 4 | a4 | 77 to 80 | 3 | 1 | 2 | 3 | 2.00 | 3603 | a structure under 10 after wave 3 |

- Counts are the D-1081 sizes (1 to 6 at most 2.00 USD, or exactly 18 at most 4.99 under D-1109, launch.py); every cap is under 5 USD (D-708).
  Deadlines by the kept formula count x 123 x 9.6 + 60. abandon_stop at most spares + 1, exhausted_stop above it,
  refusal_stop 100, REFUSAL_RESENDS 3 (GEN_API10's values).
- A wave runs only while some structure is short of 10 kept; its two steps start together. Wave ranges move up as a
  block when the folder holds fewer than 80 cards (refused seeds); A1's select drew 80 cards with 0 seeds refused, so no range moves. No wave
  targets a structure: whole contiguous ranges only, so no choice depends on an item's content.
- earlier_cards_sha256 of each step: the digest of positions 1 to start - 1 (launch.earlier_chain_digest over the earlier steps'
  select outputs, inputs\earlier_steps.json; b3: over a1, b1, a2, b2 and a3, positions 1 to 68; GEN_API11's select records it).
- Order of the two selects of wave 3: b3's select ran after a3's, because launch.earlier_chain_problems needs an unbroken chain of earlier steps (a1, b1, a2, b2, a3 for b3, positions 1 to 68, no gap and no overlap, in the plan's order a1, b1, a2, b2, a3, b3). Their generation runs side by side, as the table says. This file's step: b3 selected after a3: its select records earlier positions 1 to 68, the digest of a1, b1, a2, b2 and a3.
- (b) per step: ceil(count / 2) of count assembled (9 of 18; 3 of 6; 2 of 3). strict (b) recorded only.
- Wave 1 result this FINAL states (counts only, from role S's S_V2VAL1_FINISH_A1.json, scope the finished steps a1 and b1, result complete): after wave 1 the set rule keeps two_singles 10, teams 9, one_vs_coalition 8, three_or_more 4 (short by 0, 1, 2 and 6 of 10). No route figure (a) to (d) of wave 1 is stated here or read by the lead (D-1109, sealed). The three_or_more structure holds 2 cards in a2 and 2 in b2, so wave 2 alone leaves it under 10; waves 3 and 4 follow by the table's own rule, nothing is chosen by structure.
- Wave 2 result this FINAL states (counts only, from role S's S_V2VAL1_FINISH_B2.json, the set rule over the finished steps a1, b1, a2 and b2, computed by kept_ids.py): two_singles 10, teams 10, one_vs_coalition 9 (short 1), three_or_more 7 (short 3); kept 36 of 40. Wave 3 runs because a structure is under 10 after wave 2, by the table's own rule. Kept-ids files (SHA-256 of each id list): KEPT_IDS_A1 16 ids 2724f229ff6e43ed8010897ba89cdcf4fc952dff41214c8b74fafc910716b688 (written by the A1 finish session itself), KEPT_IDS_B1 15 ids 10d92e21012b99d7a446a15ffa303ab014873eec91e78f73d95f590ab6fc395f, KEPT_IDS_A2 3 ids 40e2c7a72ccca1789e1cb1d663f39ba34506afe837b2bcf9fba6c0220f15c217, KEPT_IDS_B2 2 ids 04d4c79bf5e7f6c38d92e28365fefd8c822913c68e8ba5c79c37598f530d013f. No route figure (a) to (d) of waves 1 or 2 is stated here or read by the lead (D-1109, sealed).
- The set rule of section 2 item 2 is now computed by external/s05/GEN_API11/kept_ids.py (SHA-256 c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d; external/ is not in git), with the same rule as before: per structure, the first 10 assembled in seed order.
- Wave 4 (a4, positions 77 to 80) runs only if a structure is under 10 after wave 3, as the table says.

## 4. Money and time
- Each step's cap is its (e) figure: "(e) Cost: a cap of <cap_usd> USD for this step". Real rate (pilot and GEN_API9):
  2.57 to 2.77 USD and 54 to 59 minutes an 18-card step, 0.77 to 0.99 USD and 17 to 22 minutes a 6-card step.
- Waves 1 to 3 at caps: 17.98 USD; real about 9.0. With labelling (worst about 33.3, real about 16.8) and the cloud
  holds (dev 2.00, validation 4.00) the worst case passes the 80 USD total by about 8 USD; it is never booked at once.
  The lead reads the spend store before each start and starts no step whose cap would take spent plus open caps above
  80 (a SORU instead). API total before: 37.866337 USD spent and one intent open (gen-api1-v2-c101729b5b77), running caps 2.00 USD (tools/loop/cloud_reference_spend.py status, 30 Nov 2026 07:11; was 36.473083 before wave 2; wave 2 spend a2 0.6476 USD and b2 0.7457 USD, both closed).
- Approval: the ONAY headings for a3 and b3 of 30 Nov in docs/loop/private/FOR_SECKIN.md carry evet lines written by the supervisor on the operator's standing rule (G-20261130-0636). Conditions: the wave table exactly; a3 and b3 only if a structure is still short after wave 2 (true, above); stop at 40; credit only; the month's spend checked against the provider's 100 USD limit before each step.
- Latest start 21:30 on approval_day (launch.py LATEST_START); approval_day = run_date; a later start needs the next
  day's heading.

## 5. Step values line (one per FINAL file, equal to run_values_b3.json)
- Step values: step b3, set v2val_1, positions 69 to 76, count 6, spares 2, abandon_stop 3, exhausted_stop 4, cap_usd 2.00
- (e) Cost: a cap of 2.00 USD for this step

- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.

## 6. What changed against GEN_API10 (runner only; fixed before any reply)
external/s05/GEN_API11 is a copy of external/s05/GEN_API10 (never edited) with: SET_PURPOSE validation; REFUSED_SETS
v2dev_1 and v2pilot_1; the reuse check against both folders (v2dev_1 48 cards 3c78668d..., v2pilot_1 48 cards
2f193d16...); step names a1 to a9 and b1 to b9; the GEN_API7 pilot gate read from S_to_lead\GEN_API7_PILOT whatever
to_lead_dir is; select records earlier_cards_sha256 UNPINNED while TO_FILL; select output and summary keep key status
counts out of what the lead reads; select checks select_sealed.json before any write (moved there after the first rented suite, 30 Nov). Module, prompts, model (claude-sonnet-4-6, bare alias, live id recorded), the
GEN_API7 pilot gate and the readings of D-1085 are unchanged. The bound commit differs from b7febf48 only by the
D-1092 strata key in config/neg_synth_v2.json: the commit and the LF SHA-256 of every bound file are in the Bound files section below; git diff --stat b7febf48 f16924b8 over the seven bound files: config/neg_synth_v2.json, 2 insertions and 1 deletion (the strata key line), the other six unchanged.

Wave 3 changes no runner file; the one new GEN_API11 file since wave 2 is kept_ids.py (with its test test_kept_ids.py), which computes the set rule from the finish hand-backs and is not part of the runner.

## 7. Cards (filled from the selects and the wave 2 finish hand-back)
- v2val_1 folder, drawn at wave 1 by role S's A1 select (S_V2VAL1_DRAW_SELECT_A1.json, schema gen-api11-v2-select-v1, commit f16924b83744d853473b22c225593ab704f3d585, config LF SHA-256 e5ca683ac219bd76e6dc40444bebeb4ec99f14aea0bef43f72c2bb916611d798, draw command with the D-1092 strata, set folder absent before): 80 cards drawn then, 0 seeds refused; the folder already existed at this step and its digest was checked against folder_cards_sha256 by the select (existing, equal); folder digest (folder_cards_sha256) SHA-256 4d215bd924f1c5bdba31b7fbefbc3317510a30d7f3b8f60f9de35e1b30f51292; cards per structure 20 two_singles, 20 teams, 20 one_vs_coalition, 20 three_or_more; 80 cards checked against v2dev_1 (48 cards, digest 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351) and v2pilot_1 (48 cards, digest 2f193d1693895d2460763452cec15854f1f05f11aa872026d704766a04b56d98), none shared (item id, seed or file digest). Pilot cards (GEN_API7, v2dev_1 positions 8 and 9) digest 13546fd199f0f3f1ddb2861e4233e69528a0b44eaf856e057a61d7bc8330a604.
- This step's cards (select hand-back S_V2VAL1_SELECT_B3.json (GEN_API11_VAL_B), commit f16924b83744d853473b22c225593ab704f3d585): positions 69 to 76 (8 cards: 6 to finish and 2 spares), cards digest SHA-256 516253053a41647552dc412252dc7c7abd0e0d1f9937e5d35da23e3d4822b966; earlier_cards_sha256 c3eee866f396db073b24777b9dcbbfdd83b6fd0d7584c46edcd1bb270469c098 (positions 1 to 68, a1, b1, a2, b2 and a3, the digest B3's select recorded and checked); folder 80 cards, folder digest 4d215bd924f1c5bdba31b7fbefbc3317510a30d7f3b8f60f9de35e1b30f51292 (equal); 0 cards shared with v2dev_1 or v2pilot_1. By structure (expected from the 8-position pattern of the structure_positions list of A1's draw hand-back for positions 45 to 68; role S did not read the list for 69 to 76 at this select, so these are not checked counts; the finish step computes each structure from the cards with kept_ids.py; no card was opened): two_singles 2 (positions 72, 73), teams 2 (74, 75), one_vs_coalition 2 (69, 76), three_or_more 2 (70, 71). No key status count is written here (D-1108).
- Rule ceiling on the drawn cards: not run at this step. By D-1109 item 2 no undecidable-share flag is read before the kept-40 check, so the free rule ceiling runs later with plan step 13 (REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40), after that check; its sealed file SHA-256 goes into the companion record then.

## Bound files, suites, review (section 8, filled)
- Bound commit: f16924b83744d853473b22c225593ab704f3d585 ("D-1092, D-1108: v2val_1 party-structure strata in config/neg_synth_v2.json", 30 Nov 2026 02:23 +03:00; the GEN_API10 bound commit b7febf482866c34be40252ba5dcc931d49744ec7 plus the strata key; only config/neg_synth_v2.json of the seven bound files differs).
- File SHA-256 values at the bound commit, over LF bytes (computed from git show f16924b8):
  - config/neg_synth_v2.json: e5ca683ac219bd76e6dc40444bebeb4ec99f14aea0bef43f72c2bb916611d798
  - config/neg_synth_small_calls_v2.json: 26f7e3713209998e604995c31fa12cb3a16a02561d64056b794031e38f57226d
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/neg_synth_small.py: 556355d9e6cd3f2e2bed7f3fbee309402cb55b4adbdaa8cdac48844f2c716022
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth_cue.py: e568fb0d76ede3be4f7dee94a2abb0b3d02ec132762c522ea156cdbe5ca468f6
  - tools/score_neg_advisor.py: b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92
- Runner external/s05/GEN_API11/launch.py: 8c2c708398de412d1575a16dcc9bad67edff8e4fece1d3094d669d3307ef0373
- Lead steps external/s05/GEN_API11/lead_steps.py: 5fc80e2201a13ac8620f6a207c4956ee2f73a946bacc657c93a68432434e6fa2
- Run values external/s05/GEN_API11/run_values.json (filled by the lead on the run day; shipped file 0a2b3df424289df7e9df289f6eb53e79005d5e4a2da00a6f3ff93806463cd85b; the wave 3 step files run_values_a3.json e2ac6ce1e40d58093f6b2c1a0c741fbbaceec5c223d4b0a07b5a210802fea57f and run_values_b3.json 39d96d0a5094ed8f51740f31ec5c73b9db90f9720ab6bc9952b12d2b625a996d (both cards_sha256 and earlier_cards_sha256 filled from their selects), with the run-day values still TO_FILL). The runner, lead steps and the other GEN_API11 files below are byte for byte the wave 1 and wave 2 files (same SHA-256 values, recomputed 30 Nov 2026 07:11; the bound files above recomputed from git show f16924b8 and HEAD, working files equal).
- Changed since the wave 2 FINAL: the wave 2 step files now carry their run-day values (run_values_a2.json 03fbbb59eba54b8fbf52a70c4a936307d6aa5bed56b69c78dd398fd950b2bd1c, was e992a5ca...; run_values_b2.json f871d034a851996f1b8b60d097fce2402ab63d09b3affde8772e3144ec00c3db, was 010b2c97...).
- New since the wave 2 FINAL: kept_ids.py c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d; test_kept_ids.py 39ef979df8675ccd722b8d9f4a74a5fada90554767b0cbe424ec04bc4fe29217.
- Other GEN_API11 files: close_killed.py 4822ed4cda4d1af76c5ffbd646e0af7082bd673a6b8d70246f6f13f1239fcbe1; fill_check.py 0309e1b66c764b7f390054ca7d91947fb8b1e830da7516bb2db98c840fc836f4; test_launch.py 299187bfed61facbc1a10bc100383848f79d48fb6234d38f6d1578ed926af0e7; test_close_killed.py ebe8f086705c725cc3875c817e02e8c5193d4dfdd0a9e91ba351cc656a9184f1; test_fill_check.py dbc077b531a6e8375bb91400aeca16c7cf0c4014e29437de5c57dc17f1045455; README.txt 66c5caf46a4eb5b30ebd0969e54452f7b451ef0fd190670bf3715737a5db5b02.
- Rented suite at the bound commit (bundle f16924b83744, us-east-1), all attempts: shimmer-loop-suite-genapi11-20261129t232657 (15 min, 0.3225 USD): test_launch.py a1 400 of 411 (the whole test_launch.py 401 of 412) with 11 failing proofs from four causes, all stale test expectations carried over from GEN_API10 (the fresh-select proofs kept select_sealed.json; GEN_API10 hand-back and session names; measure now prints pass or fail only; the intent-marker copy not rebound to its own sealed_dir), fixed in test_launch.py; launch.py select() also changed (the select_sealed.json check moved before any write, with a new proof); test_close_killed.py 541 of 541 with 3 skipped groups (no main checkout on the instance). Then shimmer-loop-suite-genapi11-20261130t002414 (23 min, 0.4945 USD): test_launch.py a1 412 of 412 (413 of 413 with its disk check), test_close_killed.py 541 of 541 with 3 skipped groups, test_launch.py b1 365 of 365.
- Laptop suite totals: test_launch.py values 41 of 41 for a1 and 41 of 41 for b1 (30 Nov, after the test fixes); test_fill_check.py 142 of 142 (30 Nov; fill_check.py unchanged since); test_close_killed.py on the rented suite only (541 of 541, above), not on the laptop. The wave 2 files had one blind Opus review against the reviewed wave 1 FINALs and the runner: RUN-OK (30 Nov 05:5x). The runner, lead steps, tests and bound files are unchanged since (hashes above), so no suite was rerun for wave 3. A blind Opus review of the wave 3 files against the wave 2 FINALs and the runner, RUN-OK required, is held before the commit of the two wave 3 files.
- GEN_API10 and earlier runner files are never edited.

## 9. Limits stated plainly
Made-up items; Claude generator and Claude annotators (D-1013); a Claude model is also the cloud arm. Cards may be
abandoned, so the set is the items the provider let through. Strata make v2val_1's overall mix unlike v2dev_1's and the
alpha's 31 items (D-1092): overall figures are indicator only, beside the per-structure readings. The set is drawn and
generated before the development bar is written (D-1108); no v2val_1 figure informs that bar.
