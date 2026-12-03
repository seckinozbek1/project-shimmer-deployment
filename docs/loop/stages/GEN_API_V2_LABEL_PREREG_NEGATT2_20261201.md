# Pre-registration: labelling of the 14 new v2dev_1 items of negotiation attempt 2 on GEN_LABEL2, one item per run, all 14 at once (1 December 2026)

Status: FINAL (the lead, 1 Dec 2026); committed once, before any label reply of any item, unchanged after one exists; a later change is a new dated file. Built from docs/loop/stages/drafts/GEN_API_V2_LABEL_PREREG_NEGATT2_SKELETON_20261201.md with the figures of the role S answers S_NEGATT2_LABEL_KEPT.json, S_NEGATT2_LABEL_SELECTS_A_R2.json and S_NEGATT2_LABEL_SELECTS_B_R2.json (counts and digests only). Where this file says nothing new, docs/loop/stages/GEN_API_V2_LABEL_PREREG_V2VAL1_20261130.md (commit 2d8a7923) and the pilot FINAL it cites apply as written: annotators, the two rounds, settlement, the D-1057 mark, the D-1091 headline base, the comparisons, the row counts, refusal handling, the conditional rule, the batch rule's cap and deadline formulas.

Decision ids: D-748, D-955, D-1013, D-1032, D-1057, D-1081, D-1088, D-1091, D-1102, D-1108, D-1118, D-1120, D-1121, D-1125; RULES_20261201 rules 3, 4, 13 and 14.

Approval cover: the operator's order of 1 Dec 2026 19:02 (each item its own labelling run, all at once, Fable as the final check, target 15 minutes) and RULES_20261201 rule 4 (spend under the 700 USD hard limit approved, G-20261201-1600, D-1127). Each item has its own heading and evet line, intent, money snapshot and LEAD_GO (one evet approves one run, as the runner requires).

## 1. What is labelled
- The 14 items of set v2dev_1 made by GEN_API12 (D-1121: positions 35 to 48, the never-started positions), from three generation steps in this order: gen_api12_dev_p1 (6 items, positions 35 to 40), gen_api12_dev_p2 (6, positions 41 to 46), gen_api12_dev_p3 (2, positions 47 and 48); every hand-back complete, 14 of 14 assembled. Inside each step in ascending item id order, as held in role S's KEPT_IDS files (S\sealed_v2dev_1_negatt2\kept, written by kept_from_builds.py: A1 part 1, B1 part 2, A2 part 3, B2, A3, B3 empty).
- No item id is listed in this file (D-1118); the digests bind them (the runner's item_list_sha: ids one per line, LF, UTF-8).
- The 14 in this order, as one list: item list digest 399d9027f0c1b4709b9db2303f2f6e7f11ee514c2ea5d1bdea1d7cca6ad87722 (count 14; the 14 one-item lists joined in order give it, checked by role S before any paid step).
- Purpose: development (sheets file work/sheets_dev.json). Labels for negotiation attempt 2's development read (D-1120, D-1125); the labeller reading is recorded only and sets nothing.

## 2. The runner and how it takes an item
- external/s05/GEN_LABEL2 (README.txt), unchanged since the v2val1 FINAL; each launch folder holds byte-identical copies (each runner file on exactly one line, the only line naming that path):
  - external/s05/GEN_LABEL2/launch.py: 30ba2efa29c6c454b5d4bdb438fc0f8670adeb624d8880d0eb67eb7f1d86d530
  - external/s05/GEN_LABEL2/api_sender.py: eb7b91ff529bee10d767c89ee24aa953886058fb509c6eb500b489e72d918dc9
  - external/s05/GEN_LABEL2/lead_steps.py: aeffda0f090c18b13a75594b2c4af10d0799d47c53fd89c8980770f1fcec03d7
  - The run values file, external/s05/GEN_LABEL2/run_values.json: the record form of each item's values; the lead's per-item copies are external/s05/GEN_LABEL2_NEGATT2/I01 to I14/run_values.json and hold no ids.
- Role-side helpers, outside every launch folder (in _xfer\lead_to_S\gen\GEN_LABEL2_NEGATT2_TOOLS): batch_plan.py (SHA-256 b2f1e3982b066e91224623b3f58eecfd4124d5ee46751aa05d4026d7a45246f2, the v2val1 file with merge), count_booking2.py (34541cdc15447eb9025a2e32d6d8564da940a3b634833e58e228ce52cc065d75), kept_from_builds.py (2555467fe7ef8c576be66077062342cc5160d1fbe95fc999771b71db57569dc9, new: writes the six KEPT_IDS files from the three parts' build folders, prints counts and digests only; proved on a fixture with batch_plan.py ids, plan and write).
- Batch rule (changed only in size, by the operator's order): one item per run, 14 runs, sizes 1 x 14 (batch_plan.py plan and write --sizes 1,...,1). Each item's three pass caps are its count's worst-case figures plus 0.00005 USD, rounded up to the cent (the v2val1 rule); deadline_seconds 4 x R x 9.6 + 60 and settle_deadline_seconds 2 x R x 9.6 + 60, rounded up; refusal_stop 10 per cent of R rounded up; R the item's rows.
- Step cap 2.49 USD an item (the intent books it); an item whose three pass caps add up to more than 2.49 takes 4.99 and its heading says 4,99.
- Items (14): rows, item list digest, sheets digest, pass caps round 1, round 2, settlement (sum), step cap, deadline, settle deadline, refusal_stop. Ids are not listed.
  - I01: 1 item, 20 rows, item list digest ddeaf6f7022dca3a05a56739da28d9d379dcedd02053677c5c110a8c9619219c, sheets digest e6b862e319729c6d35ece187efc3091dab5edf743291b79d4e34d5c791a76a64; caps 0.30, 0.30, 0.49 (sum 1.09); step cap 2.49; deadline 828, settle deadline 444, refusal_stop 2.
  - I02: 1 item, 22 rows, item list digest 95035ccb28a262c838622042c5743d5b89d8644859dd00326efb742c4e155396, sheets digest 48054e617ea6da99533881d19ee178ed3dea2d30b82ff51a1faa0c3d2177787f; caps 0.29, 0.29, 0.47 (sum 1.05); step cap 2.49; deadline 905, settle deadline 483, refusal_stop 3.
  - I03: 1 item, 18 rows, item list digest f6b4f31e1f8ddc38f96929fb07bdf68e8a8f0c1efbb9b7a361ccdf82c8b8af04, sheets digest 3dab3bd82f86f56e6d34e7768eacbba2d6b4e47b7bd4c3113f5efe35c1a6589b; caps 0.28, 0.28, 0.46 (sum 1.02); step cap 2.49; deadline 752, settle deadline 406, refusal_stop 2.
  - I04: 1 item, 17 rows, item list digest 81b18a3b192085405253d2db7c2345acb09fa3b7d72ef7926b02c63017eaa47b, sheets digest d034c60336195bf177c863e1f2cddee518265547624fdab3f47bab2fd5f4e975; caps 0.21, 0.21, 0.35 (sum 0.77); step cap 2.49; deadline 713, settle deadline 387, refusal_stop 2.
  - I05: 1 item, 15 rows, item list digest 5b974bc2e43c8ef3d9968ae6aa723c66a77e30bfc414b24f3868161178588d7a, sheets digest 66f0995a24119ee57bace2d5376c6b071cfdd172dc767b38b26a1af2587fdf3d; caps 0.19, 0.19, 0.32 (sum 0.70); step cap 2.49; deadline 636, settle deadline 348, refusal_stop 2.
  - I06: 1 item, 16 rows, item list digest 51e363b2bbede8072fe106def3c3cea2ff8cda40ec6de45276df77d2ef0500a4, sheets digest 0c03d1325ee0f44219268018594dbf6b413ef85e46bd54d3eacbbb350a85f063; caps 0.22, 0.22, 0.37 (sum 0.81); step cap 2.49; deadline 675, settle deadline 368, refusal_stop 2.
  - I07: 1 item, 27 rows, item list digest 513dec06e176073021f517294abcd02de4272e218d6bc303f47f89b0d4e57834, sheets digest 02b666aee83adf8c08880309082126db3d6af672e1346d3b1508e7e068360425; caps 0.37, 0.37, 0.61 (sum 1.35); step cap 2.49; deadline 1097, settle deadline 579, refusal_stop 3.
  - I08: 1 item, 8 rows, item list digest 60dcada2a96147d1e0d0d32b48dd4c66f58ffa2158b5118ca1d092ce768be09f, sheets digest e52f98c368fdc961c1f0844d15175e7fcd192aff961cc4b77a6b0e6aaacbc3e0; caps 0.09, 0.09, 0.15 (sum 0.33); step cap 2.49; deadline 368, settle deadline 214, refusal_stop 1.
  - I09: 1 item, 14 rows, item list digest 4a63c4a52a8b3a1b95c738f85bec3b9c78d466576b84bc31529c3917fb2b91cb, sheets digest f8be1f03b0a827236d00084e5392814a225e4a4a4951853a91486e4e435fe0a2; caps 0.17, 0.17, 0.28 (sum 0.62); step cap 2.49; deadline 598, settle deadline 329, refusal_stop 2.
  - I10: 1 item, 8 rows, item list digest 4fc3c98bcda4b777822fc4b8bc52c9c41c98512b3392ae38dd9a85ff853b11b8, sheets digest d78fba426cbe3a075bc675dbb6c324c178ec7e7646bdf2296fd5a3bb2107c246; caps 0.10, 0.10, 0.16 (sum 0.36); step cap 2.49; deadline 368, settle deadline 214, refusal_stop 1.
  - I11: 1 item, 7 rows, item list digest cbfb715ed807ec353f298e3caf62b7d195e2c5594542961f38a70944799d8641, sheets digest 4e8f81ea36a41fed3e8903ccff2ccc95ff25ea565b07fdd5a519a4cb352df906; caps 0.10, 0.10, 0.17 (sum 0.37); step cap 2.49; deadline 329, settle deadline 195, refusal_stop 1.
  - I12: 1 item, 38 rows, item list digest 71590b96998a3221000a678b72ec5690cb9453e9bbffc28fe6f32ad17937e801, sheets digest 33864ef78044fb3528cf3fdd1112a742ff991a7fc8c75f6e2f0dc143154d280e; caps 0.51, 0.51, 0.84 (sum 1.86); step cap 2.49; deadline 1520, settle deadline 790, refusal_stop 4.
  - I13: 1 item, 19 rows, item list digest 2a46bbd7ca28bd12bf0d2c2b52873b1d8925d19ffd3390be62f05536636c0d3e, sheets digest 54469f6e4880609210068b26666bfaa1d93336bcc0eb49c86c8ba83135a0b029; caps 0.26, 0.26, 0.43 (sum 0.95); step cap 2.49; deadline 790, settle deadline 425, refusal_stop 2.
  - I14: 1 item, 13 rows, item list digest 9f4ab07f210fe8aef67b55613e81e20b152a64470714c2edc410ad0ce01b6a88, sheets digest 2bdcc6f7456a15bdcb6bb0f961c297cfab117206ef99622ccc5b1a958bde3240; caps 0.18, 0.18, 0.29 (sum 0.65); step cap 2.49; deadline 560, settle deadline 310, refusal_stop 2.
  - Together: 14 items, 242 rows, pass caps 11.93 USD, step caps 34.86 USD (every item under 2.49).
- Each item: launch folder _xfer\lead_to_S\gen\GEN_LABEL2_NEGATT2_I<nn>, work folder S\GEN_LABEL2_NEGATT2_I<nn>\work, to_lead_dir _xfer\S_to_lead\GEN_LABEL2_NEGATT2\I<nn>; selects REQUEST_ROLE_S_NEGATT2_LABEL_SELECTS_A.md (I01 to I07) and _B.md (I08 to I14); paid start file start_s_genlabel2_negatt2_i<nn>_label.cmd (merge, preflight, label, settle; plain cmd.exe, started detached by the lead); finish REQUEST_ROLE_S_NEGATT2_LABEL_FINISH_A.md and _B.md; Fable review REQUEST_ROLE_S_NEGATT2_LABEL_FABLE.md. One pre-registration fetch serves all items.
- All 14 at once (operator 19:02; replaces the v2val1 "two at a time"): every item has its own heading, evet line, intent, money snapshot and LEAD_GO; the 14 intents are open together and each counts at its step cap (api_room: closed spend plus every open cap plus this cap at or below the 120 USD API ceiling).
- A run that stops (cap, deadline, refusal ceiling, a failed call such as a rate limit) is a stop under D-1088: counted, one Fable fix, a retry of that item only under a new heading; never a raised cap or a second label in the same run. Latest start 21:30 on the approval day for label and for settle.
- 2c. One file for all items, read by git show of prereg_rel at prereg_commit in role S's clone and held to prereg_sha256. Its step cap and pass caps lines carry the largest of the items.
- FINAL file name and run value prereg_rel: docs/loop/stages/GEN_API_V2_LABEL_PREREG_NEGATT2_20261201.md.
- Run values for every item:
  - set: v2dev_1 (purpose development);
  - sources: [["gen_api12_dev_p1", "GEN_API12_DEV_P1", "S_GEN_API12_DEV_P1_V2_HANDBACK.json"], ["gen_api12_dev_p2", "GEN_API12_DEV_P2", "S_GEN_API12_DEV_P2_V2_HANDBACK.json"], ["gen_api12_dev_p3", "GEN_API12_DEV_P3", "S_GEN_API12_DEV_P3_V2_HANDBACK.json"]]; handback_<name> <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API12_DEV_P<n>\<file>, set_dir_<name> <USER_HOME>\local\shimmer-roles\S\GEN_API12_DEV_P<n>\work\sets\v2dev_1;
  - item_ids: the item's id (role S's copy only); dev_items and batch_size 1;
  - commit: 2a23674dce440d46070866756600db45915a0005 (the labelling clone of the pilot and v2val1);
  - worktree_dir <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt; work_dir, launch_dir, to_lead_dir as above;
  - label_max_tokens 96, call_margin_seconds 60; caps, deadlines and refusal_stop the item's, as listed above.
- Bound commit, its full id. The line the runner reads:
- Bound commit: 2a23674dce440d46070866756600db45915a0005
- Labeller template: config/neg_synth_labeller_v2.json at the bound commit, with the D-1057 mark as its own declared field hedged_condition.
- Annotators (D-1013), the same pair in both rounds and in every item; the line in the form the runner reads:
- Annotators: claude-opus-4-8, claude-haiku-4-5 (registry tool_roles NEG_SYNTH_ANNOTATORS)
- Rounds and settlement as in the v2val1 FINAL section 2.
- "## Bound files" section below, at the bound commit.

## 3. The conditional rule and the headline base
As in the v2val1 FINAL section 3, word for word in substance.

## 4. What the lead reads and the reading
- Before attempt 2's read, the lead reads from each item only: complete, refused counts, rows read per pass, reply records against calls, open-after-settlement count, live model ids and the spend line (D-1108). No agreement figure, label or key is read.
- Development: every figure recorded only, no bar. A per-item figure is not a reading. No item is labelled again, dropped or replaced because of a figure.
- The Fable review (D-1032) is the final check: a fresh Fable session, review only, per item acceptable or not; an item not accepted goes back to a new blind round on that item only (new agents), the Opus settlement, then Fable again, until accepted; items back three times get one Bilgi line. Labels enter attempt 2's scoring only when Fable accepted the item.

## 5. Money (RULES_20261201 rule 4, D-1127)
- Step cap 2.49 USD an item (4.99 for an item over it); 14 intents together book at most 34.86 USD (sum of step caps). Real rate from v2val1: 13.38 USD for 40 items and 535 rows (0.025 USD a row); this set's rows from the counts: 242, so about 6.05 USD.
- Limits read by the lead before the starts from the spend store, never from this file: (a) Claude API total at most 120 USD, warning 105: spent plus every open cap plus these caps; (b) the provider's monthly limit of 100 USD (month from 1 Dec 03:00); (c) credit only: a balance below the sum of caps is a stop and one "yapman gereken" Bilgi line. The labelling total of D-1112 (25 USD) is replaced by rule 4.
- Time: one item's label plus settle about 3 to 6 minutes; all 14 at once.
- The lines the runner reads, the largest of the items:
- Step cap: 2.49 USD
- Pass caps: round 1 0.51 USD, round 2 0.51 USD, settlement 0.84 USD

## 6. Size of the run (chosen before any reply)
- One item per run, 14 runs at once (the operator's order, 1 Dec 19:02). Not chosen: one step of 14 (the operator asked for one run per item) and the v2val1 first-fit batches.

## 7. Recorded only (no target)
As in the v2val1 FINAL section 7, plus each item's start and end time (rule 6: every fixed step logs its duration).

## 8. Limits, stated plainly
- As in the v2val1 FINAL section 8 (synthetic items by a Claude generator, Claude-family annotators and a Claude cloud reference, the same pair in both rounds, a small sample, rows within an item not independent, settlement booked worst case).
- 14 runs share the provider's rate limits; a rate-limit error stops that item's run (no retry inside a run); such an item is retried alone under D-1088.
- The item ids are held by role S only (D-1118).

## Bound files
At the bound commit 2a23674dce440d46070866756600db45915a0005, each value the SHA-256 of git show <commit>:<path> with CRLF turned to LF (as in the v2val1 FINAL, same commit):
  - config/neg_synth_v2.json: 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  - config/neg_synth_labeller_v2.json: cf8ae94b91251a783f1664f686a366eafbce4a8a8accbe8cb7ce47934b7e55f6
  - config/agent_registry.json: 46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf
  - tools/neg_synth_label.py: 082aafcc751935130de370d79b7180af65f744de3f1e41ee2caa420ba28be6bd
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/answer_form.py: 2f6459dbdfb7ddc500bd101e09a35f4323a1d4d26b3307ae92e16bde1e839f4e
