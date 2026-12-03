# Beta pre-registration (D-955 P4; drafted from B5_merged.md of 23 Nov 2026)

Written 25 November 2026, before any item of any beta set is generated and before any beta result is read. Targets come first; results come after. It sits beside `NEG_BAR.md` and `C_BAR.md` and follows the same rule: a bar may be raised, never lowered, and any change after a number is read is a new decision, stated as such. Where this file differs from the B5 draft, D-955 wins; the differences are listed in the last section.

Rule config SHA-256: config/neg_synth.json 9dd8ae3ff587ddf207ace6d757e870a15868ceecb14a7bca7e4c56fa8c27d952 (was 6c02171d... at 691ff5cc and e34f0600... at 9c53d4ce; changed before any generation on 26 Nov by the generation-trial declaration gen_trial_1 and the generation.trial and decoding blocks, D-959, then the reply allowance 8192 to 3072 to fit the generator context of 4096 positions, D-960); config/neg_synth_generator.json 945d9193c7e7a62c052c75f9fdbd6c901909d3c22055848efaafa919be24da6f (rule commit 7a289f0a on the freeze branch)

(The line above is the hash of the same-family rule's config. The lead fills it at the freeze, before the first generation launch.)

## 1. The 0.60 negotiation target and the key check

- The 0.60 targets for M10 and M4 (NEG_BAR, D-709) stay as written. They are never lowered. Pages say "0.60 reached" or "0.60 not reached" in plain words.
- The answer key is checked first, before any beta measurement, by two blind labelling rounds on a development sample of about 40 items, following the multi-agent-annotation-review method. Each round uses two different Claude models; Fable is not used. Open items after a round are settled by two Opus agents and marked "agent decision" in the record.
- Plain statement: Claude models also sit in the tested system and in the cloud comparison. The key check is therefore not independent of Claude, and the report says so.
- Agreement is Cohen's kappa on the M10 and M4 labels (the existing 0.60 rule). If kappa is below 0.60 on M10 or on M4, the 0.60 target for that measure is unreachable by construction. It is reported as such and is never lowered.

## 2. The beta claim beside the alpha, on the same measure

Read on the validation set (section 4), with M1, M10 and M4 each reported as follows:

- Beta: above chance, at least 0.10 above B1, and at most 0.10 below the cloud model on the same items (the D-842 form).
- Alpha beside beta: the frozen alpha system is re-run on the new validation set, and its figures sit next to the beta's on the same measure. The cost of this re-run is priced before launch (STEP-COST-A) and is not started until priced.
- The alpha's old untouched figures (M1 0.955, M10 0.393, M4 0.299 on 31 items, D-928) are shown beside it, labelled as a different set (real items, not the made validation set). They are never pooled with the new figures.

## 3. Chance tests and intervals (unchanged from the draft)

- Interval: 95 percent BCa paired cluster bootstrap; cluster = item (negotiation), table (SciTab), document (ContraDoc) (GATE-SCORE-A).
- Chance: `tools/chance_test.py` label permutation, at least 10,000 shuffles, seed 20261121 (D-872). Shuffle within each item so the test respects the cluster. The comparison script and the negotiation scorer use the same chance test (the gap found in D-931). Against B1 and the cloud: paired by item.
- Level: the k-th committed reading of a claim at 1 - 0.05/2^k, split over that reading's named claims (D-395). Proposed claims per validation reading: system against B1 on M1, M10, M4.
- SciTab's beta headline is the declared macro-F1, not the alpha's accuracy over answered.

## 4. Sets and sizes

- Validation: 80 items, at least 20 per party structure, both record kinds, one frozen set, one look per round. Pilot: 40 items, opened once, then joins development. Development: as many as made.
- Indicator only: every per-structure and per-class reading; M4 against B1 or the cloud below about 60 to 100 items; M7. ContraDoc and SciTab 10-point bars are indicator only on any beta validation set; only the closed final sets (230 and 363, D-879) can carry them, and they stay closed in the beta.
- No negotiation final test yet. Its source is chosen later, from real items. Made (synthetic) items are never the final test and are never called "final test" or "untouched".
- Every set already read (the alpha's 31 untouched items, the 24-item pilot, the 15 SciTab claims, the 8 ContraDoc documents) is development from now on and is not reused as a beta test.
- Every new set records generator model, seed, card, freeze hash, and passes the leakage check against all development material before first use (NEG-SYNTH-A, GATE-LEAKAGE-A).

## 5. Generator, labeller and the generation trial

- Generator: OLMo, the copy already sealed on the rented file system. Its family is named here, before generation.
- Labeller: OLMo, in a separate blind sealed pass; the labeller never sees the generator's prompt or metadata. Generator and labeller share a family. This is stated plainly in every report on these sets: the label check is not independent of the generator's family, and it is allowed only under the narrow rule of D-955 (separate sealed passes). This is why the key check of section 1 uses Claude labellers and not OLMo.
- Generation trial: 24 items made by the OLMo generator first. It is a generation trial only. It is not the pilot set and is not scored for any claim.
- Switch threshold: the validator pass rate on the 24 trial items is the share of generated items that pass every validator check on the first generation (structure, party structure computed from declared parties, red line source present, dedup, surface-cue check), counted before any regeneration. If this rate is below 0.70, the generator switches to the declared fallback, Granite 8B, and the trial is repeated once with it. The threshold is fixed now and is not changed after the trial.
- Why 0.70: B6 describes the validators (dedup, cue check, label compare) but gives no pass-rate figure, so this is a judgement. The reasoning: validation needs 80 items and pilot 40 (120 in all) from a budget of about 400 to 455 cards, which is roughly 3 cards per kept item; a first-pass rate under 0.70 means regenerations (counted) would exceed that card budget and the 5 USD step line, and costs more than moving to the smaller fallback model.

## 6. Empty answers (unchanged from the draft)

- An empty piece is tagged "empty" with its reason; counts by reason in every score report, ids in a listing file; the next validation or pilot rechecks each earlier empty (now_answered, still_empty, not_in_this_run).
- Scores are unchanged: empties count as wrong where they already do. Beside every headline: "N of M empty (x percent)" and, where it differs, the answered-only figure named as such.
- Refusals stay and are never loosened after a result: 5 percent coverage (D-871), 50 percent oddity alarm (D-929), 10 percent negotiation drop share (NEG_BAR). "withheld" is counted apart from silence.
- Target for "fixed": zero still_empty, and an empty share at or below 2.5 percent.

## 7. Time rule and what voids it

- This file is committed, with its hash, and pushed to the private backup before any new set is generated. Its hash and time go into DECISIONS.md. The first generation launch names that hash or is refused. A set frozen before the commit is refused by the scorer.
- A measure is reported "not pre-registered" if: a target, test, level, set role or empty rule changes after any item of a new set exists; a set is read more often than its role allows or a validation result picks a threshold; a made set is called the final test; a refusal line is loosened after its result; the scorer or chance test changes after a set is frozen without a recorded re-score; the commit is not an ancestor of the first generation commit or the file's hash differs at scoring time.
- Counts and re-simulated power may be filled in later without voiding. The rule config hash line at the top is filled at the freeze and does not void.

## 8. Changes from B5_merged.md (all from D-955 unless marked)

1. Key check: now two blind labelling rounds, two different Claude models each, no Fable, open items settled by two Opus agents marked "agent decision"; the draft said two independent labellers. Claude presence in the tested system is stated.
2. Kappa below 0.60 on M10 or M4 now explicitly means 0.60 is unreachable by construction and is never lowered.
3. Beta-beside-alpha claim added: frozen alpha re-run on the new validation set (priced first), old 31-item figures beside it as a different set, never pooled. The draft compared only against B1 and the cloud.
4. Questions to the operator are removed: sizes fixed at validation 80, pilot 40; no negotiation final test yet.
5. Generator and labeller added: OLMo generator, OLMo labeller in a separate blind pass, same family stated.
6. 24-item generation trial (not the pilot) with a 0.70 pass-rate threshold switching to Granite 8B added; 0.70 is the author's judgement (no basis in B6).
7. Rule config SHA-256 line added, filled at freeze.

## 7. Generation trial, attempt 4 (written 2026-11-26 16:40 +03:00, before any paid step of it; D-990, G-20261126-1640 item 5)

- Target and measure: unchanged from section 5. The first-pass validator rate on the 24 trial items, against the fixed 0.70 switch threshold. No new target, no new threshold, no new set.
- Set: gen_trial_1 as declared in config/neg_synth.json (SHA-256 9dd8ae3ff587ddf207ace6d757e870a15868ceecb14a7bca7e4c56fa8c27d952), card seeds 30000 to 30047, inputs/items.json SHA-256 783fd2f82fc843089d888243b3ce757a9126890477210c27243e20226cc9604c. These are the same as attempts 1 to 3.
- Code: wed/pollrace 7984ee19 (tree 2337cc8aae15bd44cc6848740f113b9e32ca9ad7) merged into the lead branch after its limited rented check (ROUTE_GATE_G_7984ee19). The merge commit and its tree are written into DECISIONS before the seal. The only code change from attempt 3's bound commit 8265792f is the poll fix and its test.
- Label: attempt 4 is a new attempt, shown beside attempts 1 to 3 (no figure from any of them). It is not a repeat of attempt 3: the controller code differs.
- A good result: a first-pass rate is read on all 24 items (any value). The 0.70 threshold then decides the generator as section 5 says. A result that reads fewer than 24 items is reported with its count, and no rate is claimed.
- Stop rule: any paid failure of attempt 4 stops it, with no attempt 5.

## 9. Set sizes for the beta (written 2026-11-29 13:27 +03:00, D-1090, G-20261129-1327; sections 1 to 8 are not edited)

- The operator's word: "40+24 ama 1.0'da daha büyük set deneriz." For the beta, the validation set is 40 items and the pilot is 24 items, as config/neg_synth_v2.json split.sets declares (v2val_1 target 40 drawn 80, v2pilot_1 target 24 drawn 48). This replaces the sizes of section 4 (validation 80 with at least 20 per party structure, pilot 40) for the beta only.
- The sizes 80 and 40 move to the full version v1.0, where a larger set is tried.
- The 0.60 kappa bar of section 1 is not lowered. It is read on the 24-item pilot, and every report of it states that the sample is small.
- No synthetic item enters a final test (D-707); there is no negotiation final test in the beta.
- The Claude API total stays inside the operator's 80 USD limit (D-1081).

## 10. ContraDoc and SciTab readings for the beta (written 2026-11-29 17:03 +03:00, D-1096, D-1097, D-1098; sections 1 to 9 are not edited)

Written before any reply of either reading exists. Nothing in a set, a measure, a bar or a void rule below changes after a reply exists; a later change is a new dated section. Development data only; neither closed final set is read.

- Closed and not read: the ContraDoc final 230 (claim set b0a942ad), the SciTab final 363 and the SciTab v3 share. The seen quick subset 0127b080 is not run for these readings; if it is shown at all it is labelled seen, indicator only, never pooled.
- Systems, three, on the same items: Shimmer (beta code at the bound commit, graph relations mode off, D-1096), B1 (the bare model, one pass), the cloud Claude arm (registry alias, live model id read at the call, inside the 5.00 USD cloud cap of D-1094). No graph in either reading (D-1096).
- ContraDoc set (D-1097, D-1098): contradoc_val (BDRAW1, frozen 19 Nov: 40 groups, 71 documents, units 49e6bdf768d122d0c2c706875c660772b7660066fc9b77550247cf99e2132766, items 770df322e7a88065de1502640f2a4d366981b1e29063d9ea515bffb2ee94aae0), one document per group by the rule of the role B set check of 29 Nov 16:51 (per group the document whose SHA-256 of "D-1096 contradoc_val one per group" plus its id is lowest; 40 documents, ids 78b86e7658625416c875985e2c31753db5650e74e96458b691114c68fa76794e), minus the 6 that hit a leakage rule. Headline set: 34 documents in 34 groups, 12 contradictory and 22 not; ids SHA-256 bde0be2b460d7a764383d010939c5fa55bdfca1c84510e4c6789da83cf689a05 (sorted, joined by LF, no trailing LF) and c40d9edf46ad83fb244ffb869bc49a1ca25a4f8aee2ab1f4f3fcd0dfe47bb21a (one per line, trailing LF); 0 hits in rules 1a, 1b, 2, 3 and 4 against all 11 comparison sets and against the development fingerprints.
- The 6 removed (1 contradictory, 5 not; ids 334642252f8d0b8b760cc1115eec5a4d02769dd74a94fbbaeff1fc4d293f8066 and 85e3b7378bb59d05ca2d2b454d6b2b3957848ec66259e5e279d0f1acfb8f7887): by sorted id, (1) rules 2 and 3 against the final claim set, (2) rules 2 and 3 against the D-879 groups, (3) rule 2 against the final claim set and fix3_val, (4) and (5) rule 2 against the seen quick subset, (6) rule 2 against the final claim set. No system is run on them in any line; they are not replaced.
- ContraDoc measure: binary accuracy per document (contradiction present or absent); an abstention, an empty or a refused answer counts wrong. Cluster = document.
- SciTab reading A: scitab_val2c (frozen 19 Nov: 8 papers, 23 tables, 95 claims, 50 supports and 45 refutes; papers b5e327d171a55131a6b67e3aedb4e62fcfa05340bbf0acb58d333d648b93ca51, claims b3f7ce7a248e188a30d426b40d4bae287bad89ca80388e091223cf4880e345c8; 0 hits in every rule and every comparison). Measure: two-class macro-F1 (supports, refutes), abstention counted wrong. Cluster = table.
- SciTab reading B: unread SEM-TAB-FACTS tables (about 30) for the third class, three-class macro-F1, cluster = table, a class below 5 rows gives its count only. The table set is drawn and leak-checked by role B, and its counts and digests are written in a later dated section before any reply of reading B; reading B does not start without it. A and B are never pooled; no single SciTab headline is written.
- Bars, D-842 form, for each of the three readings (ContraDoc, SciTab A, SciTab B) separately: Shimmer at least 10 points above B1, and at most 10 points below the cloud arm, on the same items. Beside every figure: the 95 percent paired cluster bootstrap interval, the chance test (D-872: label shuffle, at least 10,000 shuffles, seed 20261121, paired sign-flip against B1) and the empty count. Each is stated in plain words as "at least 10 points above B1" or "not", never as passed or met.
- Coverage first (D-871): if more than 5 percent of a set is not answered by a system, no figure is written for that system on that set; its count is reported.
- One look per set (k = 1), logged before its score is read.
- Small samples, said plainly: 34 documents, 95 claims in 23 tables, about 30 tables. Every report says so beside the figure. The 34 widen the ContraDoc interval against the planned 40.
- Overlap with the closed ContraDoc final set: 3 of the 6 removed documents share 8-word runs with the final claim set's comparison pool (its 230 documents plus their split-group members, 311 candidates), one at cosine 1.00. Which final documents they match is not in the records; it is not computed now, so that the final set stays unopened. The final and validation sets were never de-duplicated under rules 2 and 3. At the final reading, a pairwise rerun of rules 2 and 3 names them, and the final figure is reported with and without them.
- Bound items: the bound commit and tree, the runner and scorer hashes and the controller binding of the sealed bundles are written in a later dated section before any reply; the sets, measures and bars above are fixed now.
- Voids: a change of set, measure or bar after a reply exists; any read of a closed set; a run on any of the 6 removed documents; pooling SciTab A and B; a document, table or claim found read earlier by any system (dropped and counted).

## 11. SciTab reading B set (written 2026-11-29 17:34 +03:00, D-1098; sections 1 to 10 are not edited)

Written before any reply of reading B exists; completes section 10's reading B line.

- Source: the SEM-TAB-FACTS reserve of the D-828 split (role B TTM_A, 20 Nov 2026, label-blind split by whole article): 66 tables in 39 articles, no article shared with the 38 validation tables; reserve ids 19b1615dcabccf8fc6da4f5425fc1b7b953fdf719778df4f87b99144cf829e84 (sorted, LF, no trailing LF) and 5a568416a71a9f3462c4beb6a7753422e202717cdfa441d891a1a9b3681219c8 (one per line, trailing LF); looks 0.
- Draw (role B D1098_SEMTAB_DRAW, 29 Nov 17:31, unpaid): rule SHA-256 of UTF-8 "D-1098 semtab reading B draw" plus table id, ascending, first 30 whole tables; class floor 5 per class held with no extra table. Set: 30 tables, 25 articles, 338 claims: 151 supports, 134 refutes, 53 not enough info. Table ids 32d3690e3dda8588fa4a79533c6d80988a3b2c7f077786608f3dc273d3ca5958 (first form) and 5270abe74f9bc5dd89051289327b5f6d67efeb210c1f07541e0e96ec82615a3a; claim ids 3872b3d0b538ff467f487ff9d5723196957434482832c8ff2d1202520b668ca6 and 5ea036f378f63b23de73f0ea6eb6ed297ce2da2e1b46cbb2d355acc8a49328f9.
- Leakage (the inputs of the 16:51 set check, gate_leakage.py 91d0f32d, fingerprints ad64bab9, cosine step 73f9b6a1, threshold .86): 0 tables hit in rules 1a, 1b, 2, 3 and 4 against the development fingerprints, the seen quick subset, the closed final 363 and the D-879 papers; none dropped.
- Stated plainly: every reserve table also sits in role B's own local build and stage of the whole frozen SEM-TAB-FACTS file (20 Nov), made because that build has no other form. Those copies were never sent, run, scored or looked at. No system has read these tables, so section 10's void rule ("found read earlier by any system") is not met by that build; this reading is recorded here before any reply.
- Measure and bars as section 10 says for reading B: three-class macro-F1, cluster = table, abstention counted wrong, D-842 bars, coverage first, chance test, one look. Small sample: 30 tables, 338 claims; the not-enough-info class holds 53 claims in 24 tables.

## 12. Bound items of the ContraDoc and SciTab readings (written 2026-11-30 07:05 +03:00, D-1116; sections 1 to 11 are not edited)

Written before any reply of the three readings exists. Completes section 10's "Bound items" line.

- **Correction of section 10 (D-1110, D-1111: the one system is the bare Phi-4 base in J1's config).** Section 10's "B1 (the bare model, one pass)" is read as one pass per comparator group:
  for the ContraDoc and SciTab readings both B1 and the cloud arm run the two groups judge_direct and judge_reason on the same B1
  prompts, and the better is taken, a tie to judge_reason, a group past D-241's abstain floor no comparator (D-554, D-556; the
  form the D-842 bar figures were made under, D-564: ContraDoc B1 52.5 and cloud 90.0 from judge_reason, SciTab B1 55.8 and cloud
  81.7 from judge_direct; GATE_SET.md section 8). The cloud arm runs through benchmark/baselines/cloud_reference.py (its groups),
  not cloud_reference_b1.py. If only one cloud group fits the operator's cap, judge_direct runs first and the reading says plainly
  that its cloud figure came from judge_direct alone (D-556). Section 10 itself is not edited.

- **Correction of section 10 (D-1115, D-395).** The "95 percent" interval of section 10 and of section 3 is read as the level of section 3's
  level rule: 1 - 0.05/2^k with k = 1, split over the two named claims of each reading (system against B1, system against the cloud), so
  0.9875 two-sided per claim. Section 10 itself is not edited.

- Bound commit: fc3ff657d1358aedbd8b1a913d330a47c0e439a8 (ROUTE_GATE_G_fc3ff657 ended green with its FREEZE_OK.json, 30 Nov 2026
  02:15 +03:00; counts in that file: 606 checks, 589 green, 6 skip, 11 known red (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348),
  evidence SHA-256 108179294914036d006be2056a67f4e487455698fd202114aa59c345510b7fad). Tree: c6d1adc3b93d56ccacb7460022021e8b8753ab14
  (`git rev-parse fc3ff657^{tree}`, equal to the tree in FREEZE_OK.json). Frozen tag: v1.0-beta-freeze (annotated, tag object
  e2e1c579c340b6a0122ef9d73e0ae1c2b6af6b99, dereferences to fc3ff657d1358aedbd8b1a913d330a47c0e439a8; made by tools/loop/freeze_tag.py,
  tag_preexisting false). Freeze gate folder: external/s05/ROUTE_GATE_G_fc3ff657; its FREEZE_OK.json SHA-256
  652a12afcfb8e85d11bc5efc6933e511591bf0710db480c4084cf99e6442a7a2. Shimmer and B1 are sealed from this commit. The cloud arm's code
  and the scorer of record are one separate lead-branch commit, 70b357ce75cf109c194765bcb0087f5a126a9093 (bullets "Cloud code line" and
  "Scorer of record" below; D-1114, D-1115).
- Controller binding: each sealed bundle's execution_manifest.json and seal.json bind it to the controller source hashes at the
  bound commit (CONTROLLER-BINDING). The seal job's record of each reading (request.run of BETA_CD_VAL, BETA_ST_A and BETA_ST_B) exists
  only after its seal: its SHA-256 is written in a later dated section 13 of this file, after that reading's seal and before any reply
  of that reading. A reading does not start (no part launched, no reply read, no score) without its line in section 13.
- Files read now, LF-normalised SHA-256 (CR removed; every file below is stored with LF, so the stored bytes give the same value),
  read with `git show <commit>:<path>` on 30 Nov 2026 at fc3ff657 and at 70b357ce: equal at both for every file in this bullet
  (`git diff --stat fc3ff657 70b357ce` over them is empty); the two scorer files that differ are named in "Cloud code line":
  - Runner and controller: tools/ordinary_final_run.py 9c54aac466062351dc9ac6e67e30c844ac36c3caf9ad15d620eac24b5066fd28;
    tools/ordinary_final_cloud.py 43180956a21b0887a3cca554f9fa9911eb32fcf15d6f7779f59d74eb50158a9f;
    tools/ordinary_final_bound_cloud.py 6129ade4c27672a39c9a31781c067809cc7f29224b3bb6b2ceff47d7a9855268;
    tools/prepare_ordinary_final_run.py 07779bd44383ca9003c38a66492fdcb807f874a25d7286b962a9583341f73c4c;
    tools/seal_route.py 9a8e54f2a3878ca2cf8dfecf78e5e02185afe76317ac79f724bf88511a5a23a7;
    tools/seal_route_driver.py 4fd0c3eb5994ac8228329cc2560c0931b48c20652a767f83b576b0b5b46c9b85.
  - B1 and the cloud arm: benchmark/baselines/bare_model.py 98bf35e64e22c32f20fe47ccfb2c62e4186f11fd6af50efd68a82ba0687ed0ee;
    benchmark/baselines/b1_prompt.json 25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd (the prompt digest D-1107
    pins); benchmark/adapters/common/prompt.py (the renderer) 9aa152f2f22f2321b0b57c646c26ac24c6935b6671bcccf335c27e519a28549b;
    benchmark/baselines/python_only.py daf53924fd706f3ea7a0136b906395001163c5787d94e1f039d01ab926d3fa06;
    benchmark/baselines/replay_prompts.py a18b48ea9e392d2cff70c2a026661d4f95602aa0f672eeac224b4d51a593d91b (the B1 replay pass);
    benchmark/baselines/doc_judge_prompt_j1.json 5455a87be575178c40a77f7bd6b21afa1c23b25cba425d2ab44381f7330be99a (the config of both
    the cloud prompts (build_gate_prompts) and the B1 replay prompts (doc_judge.build --b1), D-1111, unchanged; the drafted tuned config
    is unused); benchmark/baselines/cloud_reference_prices.json d068009a44d410c17330af48527ef29d5e279d0f7a2d1dbc1bfc24beb8de1977;
    config/agent_registry.json 46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf.
    cloud_reference_b1.py and cloud_reference_builds.json are not used by these readings (D-1110).
  - Graph off (D-1096): config/ontology_runtime.json 5e14c92a109bd4f0092057fac9b02c303c9dd6c45286428969e5530d22eaca37 (mode off).
- Cloud code line (D-1110, D-1111, D-1112, D-1114). The declared-sets code is NOT in fc3ff657. Under D-1114 the cloud runs from one named
  lead-branch commit holding 1be43835 and 81556372: that commit is 70b357ce75cf109c194765bcb0087f5a126a9093 (tree
  c64d47b06df3595487c30619e1c747e6c0e5be69), the same commit as the scorer of record; 1be43835, 81556372 and 033c65dd are ancestors of it
  (`git merge-base --is-ancestor`, checked 30 Nov 2026), and so is fc3ff657. The commit is fixed here and is not re-read from a moving HEAD.
  SHA-256 at 70b357ce (`git show 70b357ce:<path>`, LF bytes as stored): benchmark/baselines/cloud_reference.py
  6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371 (fc3ff657: 35e9925d2ea302bef7d2488e69585a82e604c5ac32394195371fb172391df3f2),
  benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957 (fc3ff657:
  7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb), config/cloud_reference_sets.json
  0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629 (absent at fc3ff657). These differ from fc3ff657 by the recorded edit
  that admits the beta sets (commits 033c65dd and 81556372, merged as 1be43835 after a blind MERGE-OK review). The freeze gate never ran the
  declared-set code (check 339 in the lane and a blind MERGE-OK only); no new freeze gate is made (D-1114). Neither file is one of the
  controller's bound files (tools/prepare_ordinary_final_run.py CONTROL_FILES, lines 208 to 229 at 70b357ce: ordinary_final_watchdog,
  cloud_run_watchdog, cloud_run_common, ordinary_final_run, ordinary_final_cloud, ordinary_final_bound_cloud, lambda_experiment_provider,
  loop_budget_guard, loop/instance_reaper, loop/keep_awake, run_remote_experiment, loop/cloud_reference_spend, loop/shared_paths,
  loop/standing_orders_check, seal_route, asset_build). No bound file differs between fc3ff657 and 70b357ce: `git diff --stat fc3ff657 70b357ce --`
  over those sixteen files, tools/prepare_ordinary_final_run.py, tools/seal_route_driver.py, the B1 files above and config/ontology_runtime.json
  printed nothing (30 Nov 2026). So no seal made at fc3ff657 is affected. gate-prompts (build_gate_prompts) is unchanged between the two.
  Over benchmark/ and the scorer tools, the only files that differ between fc3ff657 and 70b357ce are beta_read.py and beta_read_checks.py
  (new), cloud_reference.py, gate_score.py, cloud_reference_checks.py and cloud_reference_steering_checks.py.
- Scorer of record (D-1115; supersedes the "gate_score.cloud_arm" wording of D-1114 item 1, which beta_read composes):
  benchmark/baselines/beta_read.py at commit 70b357ce75cf109c194765bcb0087f5a126a9093 (tree c64d47b06df3595487c30619e1c747e6c0e5be69,
  gate check 817) is the one scorer of record for all three arms (Shimmer, B1, cloud) of the three readings. SHA-256 at 70b357ce
  (`git show 70b357ce:<path> | sha256sum`, LF bytes as stored, no CR in any of them):
  - benchmark/baselines/beta_read.py eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67;
    benchmark/baselines/beta_read_checks.py b88648c4729dd03f2af4f1d3a5ef853d4fdcdc43ce8413194412231616ac3ae1.
  - Modules beta_read imports from the repository (at module level: chance_test, gate_score, score_negotiation, common.metrics; inside its
    functions: doc_judge, miss_diagnosis, judge_read, choice_read, pair_judge, reply_records) and the ones they call on its path:
    benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957;
    benchmark/baselines/cloud_reference.py 6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371;
    config/cloud_reference_sets.json 0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629;
    benchmark/baselines/judge_read.py a1bd53e9758413e42aba5914f8c7ac065140c15e1ba575279822c198bceb9038;
    benchmark/baselines/choice_read.py 442f5e578f0c4e4040239bef40105e7bbc48110c11659dd954b2e2bfde1eaf58;
    benchmark/baselines/system_test.py 9d9f63ac5083caef24b1492d90323b1771c43416efc0ef27c6f34d0d5c3d7153 (gate_score.system_arm's rows);
    tools/miss_diagnosis.py 505d9d724a6ac48987f96154f659cb381f14eee54928ca2043458083cf3448b8;
    benchmark/baselines/pair_judge.py 4748cc4f26f279dfe7afac071fe1517d2a7e9f46cf77d2cd616d95770f19d766;
    benchmark/baselines/doc_judge.py b116882d3daedd5010e7e7e275c6066f3c40faee1e59d0533ce08a05a5b79e66;
    tools/score_negotiation.py 53125b389ae8129c02adb5ccd850fe0f6c6419e6626590d84c942e6d1a18cc22 (bca, _pair_bca; RESAMPLES 10000, SEED 20261109);
    tools/chance_test.py ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061 (permutation_p, paired_p; SHUFFLES 10000, SEED 20261121);
    benchmark/adapters/contradoc/adapter.py f98697ce22df6ab690e43af09cc7a5918a46a4679118171581be30f4bf5a2161;
    benchmark/adapters/scitab/adapter.py 2e7212aad0fd4f2c6e139a6f06cb700a0f6119deaec70946217f35d0c927cbaa;
    benchmark/adapters/common/metrics.py c5c17d9bbb9641942cf4350b07b514bb9b0d63d8215ec9e2bc886db74a33bd38;
    scripts/reply_records.py 7815a79ade54c8296bc2cdbd905dd8230a5e841c023226884955010f8de4fab5;
    tools/score_corpus.py ab4806c8ebff245d5e60d15dddd55181b69af04eebffdc1ae5b726d9dfe17bcb (the one gold reader, through the adapters);
    benchmark/baselines/claim_guard.py 989bcfef8cb2a111399f9672d4a78127ed3b8e038e508a7bc419e4b394b36dc6 (imported by gate_score.cloud_arm);
    tools/loop/shared_paths.py 7f25cfadc54053b28ec16b098f3172b10bda4502549a5e3dea9bc9dc3053270c (imported by gate_score). Every other module
    these import in turn is held by the commit and tree ids above. benchmark/baselines/either_test.py (fc3ff657 value
    c313fb757230480b8e520b147bfaa0ad0ae751c946f3e09cbfd4383758fe613e) is not on beta_read's path.
  - Form (beta_read.py's argparse), one call a reading:
    `py -3.12 -X utf8 benchmark/baselines/beta_read.py read --reading cd|st_a|st_b --set-file SET_IDS --keys KEY [KEY ...]
    (--b3-session SESSION [--b3-session SESSION ...] | --b3-runs RUNS.json) --b1-pass PROMPTS RUN [--b1-pass PROMPTS RUN ...]
    --cloud-prompts B1_PROMPTS [--cloud-direct RUN] [--cloud-reason RUN] --k 1 --out REPORT.json [--log LOG]`.
    Exactly one of --b3-session and --b3-runs (else exit 2); --k must be 1 (else refused); a cloud run needs --cloud-prompts; the report
    file is written once (refused if it exists); any refusal exits 4 with ids replaced by <id>; the printed lines carry counts and figures only.
  - Delivery: role B receives commit 70b357ce as a verified git bundle (the commit id and tree id above checked on its side) and scores the
    three readings with that commit only, no other scorer and no local edit. Before each score beta_read writes, and prints, one line
    "<time> beta_read k=1 reading=<r> set=<name> set_sha256=<sha> logged before any score" to <REPORT>.k1.log (or --log), before any arm is
    read. Its report records the SHA-256 of beta_read.py, gate_score.py, score_negotiation.py and chance_test.py as read from disk; those must
    equal the values above (they do on an LF checkout; a CRLF checkout would show other values and is not the scored code).
  - Each arm's chain, as coded at 70b357ce:
    - Shimmer: the B3 batch entries of the sealed batch sessions (--b3-session: per entry miss_diagnosis._entry_identity, paired B1 entries
      left to B1, any other entry refused, two B3 entries for one document refused, miss_diagnosis.resolve_run to the run folder; an entry
      with no run counted as entries_without_run) or an explicit {document id: run folder} map (--b3-runs); then gate_score.system_arm
      (system_test.system_rows, each benchmark's declared scoring mode, D-476); every set item without a label is given a row through the
      scorer (judge_read.label_rows) as ABSTAIN, never system_test.every_item's CLEAR, and counted missing.
    - B1: for each --b1-pass, pair_judge.finished_pass(prompts, run) and judge_read.b1_rows; rows of another benchmark or group refused; per
      group (judge_direct, judge_reason) the rows over all bundles, an item answered twice refused, an item outside the set refused, absent
      items added as missing, labelled through judge_read.label_rows; gold rows as gate_score.cloud_arm makes them; each group measured by
      gate_score.measure; the group chosen by choice_read.choose_group (D-554); no comparator group gives B1 no figure.
    - Cloud: per group given, gate_score.cloud_arm(benchmark, prompts, run, keys, set file, group, steering=False) on that group's own run
      folder, with each unanswered item's reason read by doc_judge.read_file, the run's measurement file and reply_records through
      judge_read.b1_rows; both groups run: choice_read.choose_group; one group run: that group if within D-241's abstain floor
      (doc_judge.BAR_MAX_B1_ABSTAIN), recorded "only <group> was run: the cloud figure comes from <group> alone (D-556)"; a group not run
      is recorded "not run", never read as all-abstain; no group run gives the cloud arm no figure.
- Sets and settings, pinned (D-1115 item 4; gate_score.declared_set checks each against config/cloud_reference_sets.json before any score):
  cd: contradoc_val34, setting None (binary accuracy, ABSTAIN wrong), cluster = document; st_a: scitab_val2c, 2-class macro-F1, a
  not-enough-info answer a miss for its gold class (D-380), cluster = table; st_b: semtab_b30, 3-class macro-F1, cluster = table. Set files
  as in "Systems and arms" (set_ids.json SHA-256 values). Gold is read only through the adapters (tools/score_corpus.py and the two adapters
  above), the keys handed in as paths; no arm and no person reads a key.
- Named claims and level (D-395, section 3, D-1115 item 4): two named claims per reading, "system against B1" and "system against the
  cloud"; k = 1, so the reading's level is 1 - 0.05/2^1 = 0.975, split over the two claims: each claim's interval two-sided at 0.9875.
- Interval of record (D-1115 item 1): BCa paired cluster bootstrap (tools/score_negotiation.bca for each arm, _pair_bca for each claim),
  one part a cluster holding its (label, gold) counts, 10,000 resamples, seed 20261109, at 0.9875 two-sided (bca is called with that seed;
  _pair_bca takes no seed argument, and its 20261109 comes from score_negotiation.resamples_of's default, SEED). gate_score.compute's
  percentile interval (and its bar_a) is written beside it as information only, and only when both Shimmer and B1 have a figure.
- Chance tests (D-872, D-1115 item 2), cluster level, 10,000 shuffles, seed 20261121, beside every figure: ContraDoc through
  tools/chance_test.permutation_p (label shuffle over the documents) and paired_p (paired sign flip per document, two-sided) as they are;
  ContraDoc holds one item a cluster, so these respect the cluster and are the form of section 3's shuffle within each cluster. SciTab A and
  B: a label shuffle within each table, and a two-sided paired sign flip of whole tables against B1 and against the cloud. The chance p values
  are information only: no threshold is set on them and no claim turns on them.
- Bars (section 10, D-842; D-1115 item 3): each claim's point difference stated in words, "at least 10 points above B1" or "not at least 10
  points above B1", "at most 10 points below the cloud" or "not at most 10 points below the cloud"; compute's bar_a (lower end above 0)
  beside as information. Indicator only on these beta validation sets (section 4); only the closed final sets could carry the bars. Every
  report states the small sample beside the figure: 34 documents in 34 groups; 95 claims in 23 tables; 338 claims in 30 tables.
- Coverage first (D-871, D-1107): ABSTAIN, empty, refused, unparsed or missing each counts as not answered; an item missing in one arm is
  not answered in that arm. Over 5 percent of a set not answered gives that arm no figure on that reading, its count only. Below that, every
  item not answered is scored wrong (ABSTAIN) in the figure, the interval, the chance tests and compute alike; the answered-only figure is
  written beside it, named as such. Empty answers (section 6): per arm the count by reason, the ids in the report's listing, and the line
  "N of M empty (x percent)". SciTab B: a class below 5 gold rows gives its count only, no per-class F1.
- Systems and arms (D-1096, D-1107, D-1111):
  - Shimmer: exposed B3 bundles of the shipped topology at the bound commit (ContraDoc compare: passages; SciTab compare: cells).
  - B1 (D-1110, D-1107): the B1 bundles' one replay pass `[{"name": "groups", "replay": true, "args": ["--paths", "sdpa"]}]`
    (passes_b1.json; D-061 item 4, exposed B1 bundles only) over each bundle's b1/replay_prompts.json: B1's own two turns
    (b1_prompt.json, common/prompt.py) in both groups, form b1, rendered by doc_judge.build --b1 under the config named above; both
    groups on the bare Phi-4 base, unsloth/phi-4-bnb-4bit, checkpoint base (D-1111, as the 13 Nov read ran; the tuned checkpoint of D-1107
    is not used and no tuned pass runs). Prompts: ContraDoc 34 items x 2 groups = 68; SciTab A 95 claims x 2 = 190; SciTab B 338 x 2 = 676.
    sdpa and one-shot prefill (PREFILL-E, D-063). Each item's B3 and B1 bundles are sealed in one request a reading and run as `paired`
    batch entries, B3 then B1 (ordinary_final_cloud.batch_schedule). The B1 figure is the comparator's group as beta_read chooses it; the
    other group is reported beside it.
  - Cloud (D-1110): benchmark/baselines/cloud_reference.py at 70b357ce run, the same two groups on the same turns (gate-prompts on role B's
    held B1-layout build, J1's config; checked 30 Nov: the B1 replay prompts and the cloud prompts carry the same system and user turns
    item for item), one run a group a reading, the registry seat model resolved live; prompt digests per reading, from role B's
    TOKEN_COUNTS.json (SHA-256 203e58bc4e92a3136071fe89e6f4b04f2edc9878b3306f1b1e19bedbfb2ab9d1; MANIFEST.json SHA-256
    2c6bb4fb0b779321f75d9cc9a26cfde8d7fdbc9363ff2d688b51b47edf14ba09, commit fc3ff657), prompt_digest_cloud equal to prompt_digest_bundles in each:
    contradoc_val34 25e2982c2474234bba55eed0bdd1fe2aa4ab3cb6db3c7f39c4ac1d9e7d682ccb (b1_prompts.json SHA-256 5a28553a2cfeb80dc31116ae0ebb4d266f8b34a9a3a3403a650ef8286efa1448; 68 prompts, 34 documents; set_ids.json 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05);
    scitab_val2c 8e5cb682d01e2b5f8e4d80c9beeb9760af7d2cce719c22910f3ddab671169d73 (a0d71d8c9c1a41b4067a1e88a42e2ff6a46abc36e8b6264e65f210676a3e6c87; 190 prompts, 23 documents; set_ids d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61);
    semtab_b30 45915499aa8d250350358a7f3cfed37d735fb7f38eee9556f03faea1426b25ac (8d0805e91eb587d40eff9d54262334e05106c7b9b06b1a9608b2fbe08a67ff79; 676 prompts, 30 documents; set_ids 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550).
    Role B's token counts (counts only): characters over both groups 407,250 / 726,693 / 2,907,068; largest prompt 10,778 / 5,821 / 7,280 characters; largest document 21,391 / 126,247 / 172,740 characters (2 / 22 / 28 prompts); local Qwen tokens total 94,480 / 241,590 / 906,426, largest prompt 2,699 / 2,314 / 2,048, largest document 5,364 / 50,448 / 48,646; b1_prompt_sha256 25a7d40e... in all three, equal to the pin.
    The comparator is the better cloud group by the same rule (choice_read.choose_group), or the one group run, as "Scorer of record" says.
  - Answer forms (D-1107): ContraDoc as is, undecided, empty, refused or unparsed counted wrong; SciTab A on the same three-label prompt
    scored two-class, a not-enough-info answer a miss for its gold class (D-380); SciTab B three-class macro-F1.
  - Comparator rule (D-554, D-1110): per reading and arm, the higher measure of judge_direct and judge_reason in the reading's metric,
    a tie to judge_reason, a group past D-241's abstain floor no comparator; fixed here before any reply.
- Cloud cap (D-1112 item 2, Seckin 30 Nov 2026 01:51, G-20261130-0151; D-1113): 28 USD in all for the cloud arm of these three readings
  (supersedes D-1094's 5.00 for them), inside the 120 USD Claude API total of D-1112 item 1, spent only from the credit already on the
  provider account (D-1113), and each run checked before its start against the organisation monthly limit of 100 USD (reset 1 Dec 2026
  03:00 Istanbul; November use in the spend store 30.89 USD at D-1113): a run that could pass 100 before the reset waits for it. The
  per-run --cap-usd of each of the six runs equals that run's own worst case recomputed from role B's TOKEN_COUNTS.json (D-1114 item 2), at the
  registry seat model's recorded prices (benchmark/baselines/cloud_reference_prices.json, claude-opus-4-8: 5.00 USD input and 25.00 USD output a million tokens),
  by BETA_CLOUD/forecast.py's formula: input tokens = chars_total / 3 (a cost bound; chars_total spans both groups, so it is about twice one group's input),
  input cost = input tokens x COUNT_MARGIN 1.10 x 5.00e-6, output cost = prompts_per_group x 2048 (PRODUCTION_MAX_TOKENS) x 25.00e-6. The worst case is the same for judge_direct
  and judge_reason of one reading:
  - cd (contradoc_val34): 407,250 / 3 = 135,750 tokens; 135,750 x 1.10 x 5.00e-6 = 0.7466; 34 x 2048 x 25.00e-6 = 1.7408; worst 2.4874, cap 2.49 USD.
  - st_a (scitab_val2c): 726,693 / 3 = 242,231 tokens; 242,231 x 1.10 x 5.00e-6 = 1.3323; 95 x 2048 x 25.00e-6 = 4.8640; worst 6.1963, cap 6.20 USD.
  - st_b (semtab_b30): 2,907,068 / 3 = 969,023 tokens; 969,023 x 1.10 x 5.00e-6 = 5.3296; 338 x 2048 x 25.00e-6 = 17.3056; worst 22.6352, cap 22.64 USD.
  (Caps are rounded up to the cent; they use the larger worst cases above rather than the 2.11, 5.53 and 19.97 USD that half of chars_total would give, so cloud_reference.py's group_fits check, which holds a run's whole worst case, never stops a run before its cap does.)
  Running rule (D-1114 item 2, recorded by the lead before each start, since the code checks only the 120 USD ceiling): a run starts only if the closed actual spend of the
  earlier beta cloud runs plus its own cap is at or under 28 USD. Order: judge_direct on cd, st_a, st_b, then judge_reason on cd, st_a, st_b; a run that no longer fits is not
  started, never squeezed or raised, and its reading says its cloud figure comes from judge_direct alone. Room needed before each start (28 minus the cap): cd 25.51, st_a 21.80, st_b 5.36 USD of closed
  actual spend at most (the same numbers for the judge_reason runs). The six caps sum to 62.66 USD, so all six cannot be certain to start; st_b needs the closed cd and st_a direct runs together at 5.36 USD or less,
  and a judge_reason run starts only if the closed total of all runs before it allows it (st_b judge_reason needs the closed total of the five earlier runs at 5.36 USD or less, which st_b judge_direct's
  own actual spend makes unlikely; it is not started if it does not fit). Start: after 1 Dec 2026 03:00 Istanbul (the organisation limit reset, D-1113), each run also checked against the December figure.
  Six runs, one at a time (D-1112 item 2; D-401 item 3a; D-1114 item 3): each cloud run starts only under its own FOR_SECKIN heading with the operator's evet line, and that heading and line are recorded in a dated section 13 line before that run starts.
  Role B's token counts replace the earlier assumed counts (cd 2.86, st_a 5.91, st_b 20.09 USD a group on assumed counts). A cap is never raised after a reply exists.
- Rented forecast (tools/loop/step_cost.py, A10 1.29 USD an hour, x1.3, asset copy MATCH; each step under 5 USD with and without the
  asset copy, D-708; two B1 groups on Phi-4 base, D-1110, D-1111): BETA_CD_VAL seal 0.95 and five parts (7, 7, 7, 7, 6 documents) 3.16 x 4 and 2.77, total
  16.35 USD; BETA_ST_A seal 0.84 and three parts (8, 8, 7 tables) 2.94, 2.94, 2.63, total 9.34; BETA_ST_B seal 0.87 and eight parts
  (4, 4, 4, 4, 4, 4, 3, 3 tables) 2.71 x 6 and 2.15 x 2, total 21.44. All three 47.13 USD (one B1 pass was 37.98). Estimates; make_plan.py
  reprices after staging; actuals replace them in the score reports. The B1 minutes behind these figures (5.0, 7.0 and 12.5 min an entry,
  two groups) are estimates from DECISIONS line 569 and the 13 Nov B1CO and B1SC costs (Phi-4 base; reasoning about 37 s a short prompt,
  D-277; the per-prompt rates 0.45 and 0.37 min are the measured B1CO and B1SC averages over both groups), not a measured paired run on
  these sets.
- Order: (1) the freeze gate green and tagged, this section committed and backed up; (2) the role B request (Shimmer workloads with their
  B1 items, the cloud builds, token counts), and commit 70b357ce sent to role B as a verified git bundle; (3) build.py and make_plan.py in
  the three folders, forecast.py; (4) the three seal requests and seals, one after another on a quiet ledger (launch chain); after each seal,
  section 13's line for that reading (its request.run SHA-256), then that reading's parts side by side; the six cloud runs one at a time on
  the laptop from 70b357ce, judge_direct first, beside the rented parts, each after its evet line; (5) role B scores each reading once with
  beta_read.py at 70b357ce (k = 1, logged before the score is read), all three arms on the same items, coverage first (D-871).
- Decided items:
  1. Cloud code line: decided (D-1114); the commit is 70b357ce, named above with its three hashes.
  2. Scorer per arm: decided (D-1115); beta_read.py at 70b357ce for all three arms, named above with its module hashes.
  3. Cloud cap: the total is decided (28 USD, D-1112) and the per-run caps are set (2.49, 6.20, 22.64 USD). The six caps sum to 62.66 USD
     against 28 in all, so the running rule decides which runs start; each run's evet line is recorded in section 13 before it starts.
  4. B3 loader: role B scores with --b3-session first. Only if beta_read refuses that form (miss_diagnosis._entry_identity finds an entry
     that is neither a B3 entry named <benchmark>_<document id> nor a paired B1 entry) does it score with --b3-runs, the {document id: run
     folder} map taken from the sealed batch entries. Both the refusal and the map's SHA-256 are recorded in that reading's section 13 line
     before its score is read. A refused --b3-session call writes no report and reads no score, so it is not a look, although its k = 1
     log line stays in the log beside the second one.
  5. The B1 checkpoint of both groups: decided (D-1111), the bare Phi-4 base (unsloth/phi-4-bnb-4bit, checkpoint base) in J1's config
     unchanged (doc_judge_prompt_j1.json 5455a87b..., GATE_ATTEMPTS.md line 20); D-1107's tuned checkpoint is superseded.

## 13. Dated records of the ContraDoc and SciTab readings (opened 2026-11-30 08:09 +03:00, D-1117; sections 1 to 12 are not edited)

Each line below is written before any reply of the reading or run it names, and before any score is read.

- 2026-11-30 08:09 +03:00, D-1117 (set id form; no reply of any arm exists; nothing changes in membership, counts, metric, bars or scorer code). The set files role B delivered (cloud/<set>/set_ids.json, SHA-256 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05, d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61 and 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550, the files section 12 pins) list the 12-hex opaque ids of benchmark/adapters/common/ids.py, while config/cloud_reference_sets.json pinned the original id lists of sections 10 and 11, so cloud_reference.py refused the set before any call and beta_read.py would have refused it at scoring. Role B recomputed every opaque id from its original lists at fc3ff657 (ids.py LF SHA-256 87b8943a3f53ae8bd57fdba1207f92bbbcdcd25226cb45e8884c50d164e2338f; semtab_b30 under the adapter namespace semtabfacts, as built) and reported, for all three sets, that the original lists reproduce the pre-registered pins, that the opaque ids equal the set files as sets and with each item under its own document, one to one, and that the same ids are in the prompts, the held builds and the bundles (BETA_VAL_IDCHECK.json). The lead matched each pre-registered pin to the manifest digest role B reproduced. config/cloud_reference_sets.json now pins the opaque id lists and keeps the original pins as source_pins: commit cf07f9bdf282a83ea94014226ff02865b3998e9a, file SHA-256 372b9dd2af9b3cb9ccbc4124e32a01909879922c7f7f0c0d506b8a21bfe47d17. The scorer of record and the cloud code line move from 70b357ce to cf07f9bd; beta_read.py, cloud_reference.py and gate_score.py are byte-identical at both (git diff empty), and checks 339 and 817 run alone at cf07f9bd: 2 of 2 green.
- 2026-11-30 08:09 +03:00, start time of the cloud runs. Section 12 says the six cloud runs start after 1 Dec 2026 03:00, for one reason only: the organisation monthly limit of 100 USD (D-1113). The month's Claude API use is 37.87 USD with 2.00 USD of caps open, and the six runs together are held to 28 USD, so no run can pass 100 in November. The runs start today, one at a time in the section 12 order, each only under its own FOR_SECKIN heading with the operator's evet line, recorded in a line here before it starts, and each still checked against the 28 USD room rule and the 100 USD month before it starts (supervisor, G-20261130-0752).
- 2026-11-30 08:53 +03:00, BETA_CD_VAL seal record (before any reply of the ContraDoc reading; its parts u1 to u5 have not started): the seal job of all 68 bundles (34 B3, 34 B1) ended with workload_return exit 0 (0.602 USD); request.run/seal.json SHA-256 36b71ace932e8f18f43b77fff8ceb7cd73b0999b90eff454a0b5a7169b42ddf7, request.run/execution_manifest.json 0000e8f277561fe3e463ab347102c1d081445020aa4a95d51a3a748a5a08e338, request.run/batch_manifests.json 37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570; bound commit fc3ff657.
- 2026-11-30 10:51 +03:00, cloud run 1 of 6 (before any reply of it): ContraDoc contradoc_val34, group judge_direct, cap 2.49 USD (plan worst case 2.11), under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 1 / 6, ContraDoc (contradoc_val34), judge_direct, en çok 2,49 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 1/6 ContraDoc judge_direct en çok 2,49 dolar)" (written by the supervisor on Seckin's 10:49 word, G-20261130-1049). Spend store before: 39.77 USD spent, 2.00 USD open caps; November plus this cap 44.26, under 100; cloud runs so far 0 plus 2.49, under 28. Model alias claude-opus-4-8, deprecations page read 2026-11-30, not deprecated.
- 2026-11-30 11:04 +03:00, cloud run 1 of 6 ended (counts only, no score read): 34 of 34 answered, 0.5315 USD (0.0598 before the usage-field stop, 0.4717 after the resume), folders output/cloud_reference/beta_cd_judge_direct and beta_cd_judge_direct_r. Cloud run 2 of 6 (before any reply of it): SciTab two-class scitab_val2c, group judge_direct, cap 6.20 USD, under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 2 / 6, SciTab iki sınıflı (scitab_val2c), judge_direct, en çok 6,20 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 2/6 SciTab iki sınıflı judge_direct en çok 6,20 dolar)"; cloud runs so far 0.53 plus 6.20, under 28; November about 40.3 spent plus 2.00 open plus 6.20, under 100. The usage-field fix of 11:02 (cloud_reference.py, check 339 PASS) is in place; it changes no prompt, set, metric, bar or scorer.
- 2026-11-30 11:11 +03:00, cloud run 2 of 6 ended (counts only, no score read): 95 of 95 answered, 1.4498 USD, folder output/cloud_reference/beta_st_a_judge_direct. Cloud run 3 of 6 (before any reply of it): SEM-TAB-FACTS semtab_b30, group judge_direct, cap 22.64 USD, under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 3 / 6, SEM-TAB-FACTS (semtab_b30), judge_direct, en çok 22,64 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 3/6 SEM-TAB-FACTS judge_direct en çok 22,64 dolar)"; cloud runs so far 1.98 plus 22.64 is 24.62, under 28; November about 41.8 spent plus 2.00 open plus 22.64, under 100.
- 2026-11-30 11:29 +03:00, cloud run 3 of 6 ended (counts only, no score read): 338 of 338 answered, 4.0352 USD, folder output/cloud_reference/beta_st_b_judge_direct. Cloud run 4 of 6 (before any reply of it): ContraDoc contradoc_val34, group judge_reason, cap 2.49 USD, under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 4 / 6, ContraDoc (contradoc_val34), judge_reason, en çok 2,49 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 4/6 ContraDoc judge_reason en çok 2,49 dolar)"; cloud runs so far 6.02 plus 2.49 is 8.51, under 28; November about 45.8 spent plus 11.98 open (an old 2.00 and two label batches at 4.99) plus 2.49, under 100.
- 2026-11-30 11:34 +03:00, cloud run 4 of 6 ended (counts only, no score read): 34 of 34 answered, 0.7038 USD, folder output/cloud_reference/beta_cd_judge_reason. Cloud run 5 of 6 (before any reply of it): SciTab two-class scitab_val2c, group judge_reason, cap 6.20 USD, under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 5 / 6, SciTab iki sınıflı (scitab_val2c), judge_reason, en çok 6,20 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 5/6 SciTab iki sınıflı judge_reason en çok 6,20 dolar)"; cloud runs so far 6.72 plus 6.20 is 12.92, under 28; November about 46.5 spent plus 11.98 open plus 6.20, under 100.
- 2026-11-30 11:47 +03:00, cloud run 5 of 6 ended (counts only, no score read): 95 of 95 answered, 1.8091 USD, folder output/cloud_reference/beta_st_a_judge_reason. Cloud run 6 of 6 (SEM-TAB-FACTS judge_reason, cap 22.64) not started: closed actual spend of runs 1 to 5 is 8.53 USD, and 8.53 plus 22.64 is 31.17, over the 28 USD room rule (section 12); per that rule and D-556 the SEM-TAB-FACTS cloud figure would come from judge_direct alone unless Seckin raises the room (asked in FOR_SECKIN).
- 2026-11-30 11:51 +03:00, cloud run 6 of 6 (before any reply of it): SEM-TAB-FACTS semtab_b30, group judge_reason, cap 22.64 USD, under the FOR_SECKIN heading "2026-11-30 ONAY: beta bulut koşusu 6 / 6, SEM-TAB-FACTS (semtab_b30), judge_reason, en çok 22,64 dolar (Claude API)" and its line "Seckin: evet (beta bulut koşusu 6/6 SEM-TAB-FACTS judge_reason en çok 22,64 dolar)". The room for this run only is 32 USD by Seckin's word of 11:50 (G-20261130-1152, answering the 11:47 SORU, option a); closed actual spend 8.53 plus 22.64 is 31.17, under 32; November about 50 spent plus open caps plus 22.64, under 100. No set, prompt, metric, bar or scorer changes.
- 2026-11-30 17:49 +03:00, D-1119 retarget (before any reply of the three readings; the readings' own folders BETA_CD_VAL, BETA_ST_A and BETA_ST_B are retargeted from commit fc3ff657 to commit e9cccd287d64a628b7b1bc546bc901fdcb00941c, frozen tag v1.0-beta-freeze-2, freeze gate ROUTE_GATE_G_e9cccd28, which ended green at 17:46 +03:00: 607 checks, 590 pass, 6 skip, 11 known red (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348), failing none, integrity true; the old tag v1.0-beta-freeze stays on fc3ff657). Nothing else in section 12 changes: the sets, measures, bars and the scorer of record (beta_read.py, hashes above) are the same, and every bound controller, runner, B1 and scorer hash above reads the same at e9cccd28 as at fc3ff657 and 70b357ce, except the files D-1119 and the recorded cloud-code edits changed (tools/loop/standing_orders_check.py, benchmark/baselines/cloud_reference.py, which also carries the 11:02 usage-field edit, and config/cloud_reference_sets.json, which carries the D-1117 set-id edit; checked by git show e9cccd28:<path> | sha256sum). fc3ff657 never produced a reply of any arm of these readings, so no reading was made at it; the seals made at it are void and the readings are sealed again from e9cccd28 (section 13 lines for the new seal records follow before any reply).
