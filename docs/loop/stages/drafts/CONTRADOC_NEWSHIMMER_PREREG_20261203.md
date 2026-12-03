# ContraDoc on never-read documents with the new Shimmer (D-1277 fixes): pre-registration (DRAFT, 3 December 2026)

Status: DRAFT. Written 2026-12-03 03:11 +0300 by a lead helper under D-1273 (Seckin 01:34, G-20261203-0135: a
new-document ContraDoc paid run with the fixed Shimmer, inside 750, N reduced if needed), D-1277, D-1279, D-1280 and
Opus check 2 of the D-1277 fixes (03:00, its blocking items (1), (2), (3) and (9)). Modelled on
docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md (FINAL, SHA-256 79e25a12, "the model prereg" below); its structure
and wording are kept where they still apply. Nothing launched, staged, drawn, spent or read for this text; no
benchmark key, run output, reply text, input or role folder was opened. It becomes FINAL when every TO_FILL (list at
the end) is filled, two blind Opus reviews are answered, and the line "CONTRADOC_NEWSHIMMER_PREREG FINAL sha256
<hex of this file>" with its commit is in DECISIONS, before the first launch and before any reply exists.

Heading for every table of this run (rule 2): "ContraDoc is a side measure, a no-harm check: Shimmer keeps the bare
model's ability here (roughly equal is the expected and acceptable result); no main claim rests on it."

## 1. The question, and what the pool allows

On ContraDoc documents that no arm has run or read, how do quote-checked Shimmer at the new commit (the D-1277 fixes),
the bare model (B1) and the cloud reference compare in binary accuracy per document? Same documents, same scoring,
every arm. Plus, declared now as descriptive lines: does the fixed pipeline settle and keep pairs at all (D-1245: the
near-copy N 20 kept 0 pairs in 20 of 20 for want of a passage_pair value).

Which documents are unread, from the records (ids by set and index only, no label opened):

| Set | Status in the records | Use here |
|---|---|---|
| CD_FRESH_60 _01 to _20 (the near-copy N 20) | run and scored (D-1231, D-1246); read document by document by two role B root-cause readings (D-1272 track 2, 01:53 and 02:18) and re-scored (02:59); the D-1277 fixes (2), (3), (6) and their values were designed from those readings | excluded: design data |
| CD_FRESH_60 _21 to _40 | run on m3 and m4 at e9cccd28 (B3 and B1), both ended early by D-1233 outside the N 20 reading; never copied to role B (D-1168 note, D-1192: only the _01 to _20 entries) and never scored or read; their cloud prompts were built (role B e00538bb, lead rebuild 642e9f4c) but never sent (D-1231 replaced D-1230) | excluded: unread, but outputs of another version exist on them; left for 1.0 so no reader can set two versions side by side on the same documents (D-1243) |
| CD_FRESH_60 _41 to _60 | drawn, staged and sealed by role B at e9cccd28 (model prereg 9, 9.1: "Documents _41 to _60 are not run and stay unread"; D-1211: in neither cloud subset); no arm has run them; no reply exists | the pool of this run |
| DEV_contradoc_decision D1 and D2 (15 development documents) | the passage_pair value 0.95 was chosen on them (D-887, D-918) | excluded |
| QUICK subset (40 Q documents) | seen and scored (D-885, D-887) | excluded |
| UNT_contradoc_d (8), contradoc_val34 (34 and its 6 removed), NEWPOOLS fresh60 (60), alpha 8, development 15, gate claim and quick sets, BDRAW1, fix1 to fix3, TRIAL40, BUNT, the ratchet documents | read or drawn (the 696 of the model prereg, section 1) | excluded |

So the pool is 20 documents, cd_fresh_60_41 to _60, and every limit of the model prereg's section 1 holds for them:
"never read by any arm, but from the same ContraDoc source groups as read documents (tier 1) or flagged near-copies of
them (tier 2): not a held-out claim" (ContraDoc held 0 clean documents, D-1184). Their make-up follows from counts
already recorded, no label opened: all 60 hold 53 positive and 7 negative (tier 1 48 and 2, tier 2 5 and 5); the first
40 hold 34 and 6 (tier 1 30 and 2, tier 2 4 and 4); so _41 to _60 hold 19 positive and 1 negative (tier 1 18 and 0,
tier 2 1 and 1).

## 2. The set and N

The run uses the first N documents of the model prereg's sealed order inside the pool, cd_fresh_60_41 onwards. N is
fixed now by the money rule of section 7: **N 14 (cd_fresh_60_41 to _54), two A10 machines of 7 documents each
(m1 _41 to _47, m2 _48 to _54).** N is never grown after a launch. Documents _55 to _60 are not run and stay unread.

Size rule, written before any reply: each machine's guard cap stays within the ContraDoc row of the re-sizing
addendum (docs/loop/stages/drafts/NEG_DEV36_RESIZE_ADDENDUM_20261203.md section 3: 7.55 USD for the run, two caps of
3.7733, so hold at most 90 minutes); the guard deadline 1.95 x hold - 10 = 165.5 minutes must cover light_run's
longest follow 12 + RUN + (2 x ITEM + 5) + 4 with 4 minutes to spare, so with ITEM 20 (D-1195) RUN is at most 100;
the run window must hold 1.3 x n x t + 7.65 (D-1214's rule), t the per-document time at the new commit. t is not
measured at the new commit; the measured basis (model prereg 12.2, slowest NEWPOOLS chunk, both arms) is 6.29
minutes a document at 40 pairs (80 JUDGE calls); the new cap is 60 pairs (120 JUDGE calls, D-1279), so the whole
document time is scaled by 1.5, t = 9.44 minutes (an upper bound: B1 and the fixed set-up do not grow). Then
n = floor((100 - 7.65) / (1.3 x 9.44)) = 7 a machine, N = 2 x 7 = 14.

N 20 does not fit: 10 a machine needs RUN 131, follow 192, hold 106, cap 4.44 a machine, 8.89 for two, 1.34 above the
row. It is not taken.

The class counts of the first 14 are counted by role B before the launch (counts only, positive and negative, and
by tier), TO_FILL 3. The pool holds one negative document, so the first 14 hold 13 or 14 positives: the majority
floor is at least 0.929, the negative recall rests on at most one document, and balanced accuracy is undefined when
the 14 hold no negative. This is said beside every figure (section 5).

Staging (STAGE-A, light path, rule 18): the CD_FRESH_60 seal at e9cccd28 cannot carry the fixes and is not used. Role
B stages cd_fresh_60_41 to _54 fresh at the merge commit (one keyless bundle a document, tools/stage_workload.py, B1
items, the cloud held layout and a set file of exactly these 14 in gate_score.set_items' contradoc shape, set name
cd_fresh_60_n41_14; TO_FILL 4); staged_digests and passes SHA-256 go into TO_FILL 4. A development-path run, unsealed,
from a bound commit; no sealed claim is made.

## 3. Version, commit and declared values (all before any reply; Opus check 2 item (9))

- Version label (D-1243): "new Shimmer <merge commit>" for the pipeline arm and for (d); B1 "bare model at <merge
  commit>"; the cloud by its model id, read live. The merge commit is the D-1277 merge into the lead branch after
  Opus check 1's fixes: TO_FILL 1 (commit, tree, and the fix commit it carries, after 8ecf0b7f).
- config/semantic_thresholds.json SHA-256 at that commit: TO_FILL 2a. config/passage_pairs.json SHA-256 at that
  commit: TO_FILL 2b.
- passage_pair 0.95, from D-918 by D-887's rule (development records DEV_contradoc_decision D1 and D2, 15 documents,
  600 pairs, development accuracy 0.533, 2 of 15 documents detected), declared in config by D-1277 (1); note fixed
  beside every figure: "measured on development records before fixes (2) and (3)". Opus check 2 confirmed that no
  change to passage_pairs.json, sentence_split.py or choice_decision.py lies between 01ae4f9f and 31d1e124, so the
  value applies to the old split and the global top 40 as the note says, and is not re-chosen on any set.
- Fix (2): a sentence ends at a stop directly followed by an uppercase letter when the preceding token is a lowercase
  word of at least 3 letters (declared in config, D-1279); structure only, never a signal. Fix (3): per-passage pair
  coverage, 1 best neighbour per passage, adjacent passages stay candidates, the global ranking fills to the cap of
  60 pairs a document (120 JUDGE calls; D-1279). Fix (6): VERIFIER's unprompted figure relations are held to the
  figure check before they keep record_verdict (D-1277 (6), in agent_wrapper.run_task). The exact config keys and
  values at the merge commit: TO_FILL 2c.
- Disclosure, fixed beside every figure: "Fixes (2), (3) and (6) and their values were chosen after reading the errors
  on the 20 near-copy documents (cd_fresh_60_01 to _20), so those 20 are design data; they are not in this run and no
  figure here is compared with them."
- JUDGE pair records are now typed: with a passage_pair value a pair whose both orders are FLAG becomes a record
  (relation contradiction, record_verdict irregular, quote and quote_b, text_screened true, source_rule_id), which
  records.is_typed_record accepts and mapping.classify reads as FLAG, and which the quote-checked reader (quote_read,
  typed records with quotes) now sees. On the near-copy 20 no such record existed (D-1246). The quote_read pin is the
  one config/shimmer_system.json names at the merge commit: TO_FILL 5 (dab9b6f4 unless the D-1272 side-source branch
  is merged with its own addenda, D-1275; the side source stays off here).
- Split stamp: saved pair rows carry the split that made them and readers refuse another split (Opus check 1); every
  re-reader runs at the merge commit. Field names at the merge commit: TO_FILL 2c.
- Not in this run: fix (4), a second-family judge, and fix (5), a whole-unit plan (D-1277). The run measures fixes (1),
  (2), (3) and (6) together; no part is attributed to one fix.

## 4. Arms and composition (D-1150, rule 22)

| Arm | What |
|---|---|
| (d) quote-checked Shimmer, the headline | B3 at the merge commit composed with B1 on the same documents by quote_read.build_quote_arm through fallback_read_v2, as shimmer_system declares |
| B1, bare model | B1 at the merge commit, the pinned B1 prompt (TO_FILL 5: b1_prompt.json SHA-256 at the merge commit), same documents, same machines |
| cloud reference | judge_reason, as the model prereg (config/cloud_reference_sets.json, same model alias read live, same scoring); a new declared set entry for cd_fresh_60_n41_14 (TO_FILL 4) |
| pipeline alone | B3 without composition, shown beside, never the headline |

The cloud arm fits: it is API spend, outside the 750 Lambda limit, on its own ceiling (D-S121; credit left 60.99 at
20:46 on 2 Dec, less 0.43 for the first20 cloud run and the causal cloud read's actual spend, TO_FILL 6), 14 calls,
cap 3.0 USD, expected about 0.30 (first20: 0.4313 for 20 calls).

No plain Shimmer run (rule 22). Fixed sentence beside the (d) figure: "Selected on these test sets, after their
results were seen; it is at the bare model's level, not shown above it, and part of its answers are the bare model's."
Beside it the kept and taken counts as quote_read prints them.

Retry rule (rule 21 point 4): no arm is retried. A document with a run but no reply counts F in that arm; a document
the run window's STOP never started is reported as never run, not F (D-1214). The same for all arms.

## 5. The bar and the outcome words, written before any number

Primary measure: binary accuracy per document at full coverage (an abstention, empty, refused or unreadable answer
counts wrong), cluster = document (one per source group).

Three paired comparisons, each a paired percentile bootstrap over the documents (2000 draws, seed 20261203, 95
percent) and an exact two-sided McNemar on the discordant documents, by benchmark/baselines/cd_fresh_paired.py
(68508899 at FINAL of the model prereg; pin at the merge commit TO_FILL 7): (d) against B1, (d) against cloud, B1
against cloud. One family, each read at 0.05, uncorrected for the three, and the report says so.

Outcome words, one per comparison, checked in this order:
1. "not a reading": role B's read STOPs (one re-placement allowed for a mechanical fault, before any figure), or a
   machine ran on a type other than gpu_1x_a10, or a run's provenance commit is not the merge commit, or a machine is
   not back by the read time (faults listed mechanically from run metadata by cd_fresh_paired.py faults mode; figures
   still shown).
2. "X above Y on this set": interval lower bound above 0 and McNemar p below 0.05.
3. "X below Y on this set": interval upper bound below 0 and McNemar p below 0.05.
4. "no difference shown": otherwise.

Power, said in advance: at N 14 a word needs at least 6 discordant documents against 0, a 42.9 point difference (50
points with 8 against 1). With a majority floor of at least 0.929, a shown difference would mean the lower arm is
far below always answering "contradiction". "No difference shown" is the expected word for every comparison; it is
a limit of the set, not evidence of no effect. Fixed sentence beside every comparison: "At this N a shown difference
means one arm is far below always answering the majority label; "no difference shown" does not mean equal."

Declared descriptive lines (no word, no interval), from run records by role B: per arm the positives detected (k of
the positives); for B3 the documents with at least one kept pair, the pair decisions settled and unsettled (sums over
the N), and the pairs proposed against the cap of 60.

Beside every figure, never in its place (rule 20): a gate line with coverage, F counts, never-run counts, cap kills,
late items, the tier split, the class counts and floors of the 14 (TO_FILL 3), per-class recall with its count
("k of n"), balanced accuracy where both classes are present (else "undefined: no negative document"), the majority
and minority floors, a plain line for an arm at or below the majority floor (cd_fresh_classes.py, pin TO_FILL 7,
`--expect-counts` from TO_FILL 3), the version label, and the full-gate line (section 8).

No-space cut count (Opus check 2 item (2)): for every document the number of sentence ends made by fix (2) (the
per-document count on the saved row, TO_FILL 2c), reported by gold class (sum, median, documents with at least one),
beside the figures. On the near-copy 20 such stops sat more often in positives (11 of 16 against 1 of 4, D-1272), so
the split is stated as a possible trace of how the files were made; it is never a signal and no figure is adjusted
by it.

Coverage rule (Opus check 2 item (3)): D-920's, as role B's scorer applies it: a document is answered when its run
holds saved pair decisions (pairs asked in both orders); contradictory with a kept pair at 0.95, else judged none; not
answered only when no pair decision was saved. tools/coverage_check.py (which asks every pair CLEAR in both orders) is
not used. Scorer file and SHA-256: TO_FILL 7. Under rule 20 the coverage result is a gate line; the accuracy is
computed at full coverage whatever it says.

Rule 21: budgeted accuracy BA = C/(N - min(A, 0.05N)) per arm through benchmark/baselines/budgeted_score.py
(a668d50f), seed 20261203, with coverage, selective accuracy, escalation rate, strict accuracy, effective reliability
and F rate beside it; not-sure forms per arm stated from the pinned prompts at the merge commit (TO_FILL 5; at
e9cccd28: B3 none, B1 and cloud 06be3f2d) with "not like for like" where they differ; excess abstentions go to the
escalation queue (ESCALATION_QUEUE.md) as one blind batch.

Alpha line (rule 19) beside every figure: ContraDoc 0.875, 7 of 8 items, Wilson 95 percent [0.529, 0.978], plain
Shimmer, alpha, other documents. It is the bar line only: no difference is computed or worded against it (D-1243).
Conflict noted for the lead: rule 19 asks for the line, D-1243 forbids cross-version comparison; resolved here by
showing it as a bar, not a comparison.

No comparison with the near-copy 20 (D-1231, D-1246, the 02:59 side re-score) or with any figure of another
version (D-1243): not in a table, a sentence or a difference.

One look: the words are fixed once at the read time on all N documents; anything finishing later is on a separate
line "after the read time, not part of the outcome" (rule 13).

## 6. Machines, chunks, time and read time (light path, A10 only, 1.29 USD an hour)

- Runner tools/loop/light_run.py run at the lead tip (blob SHA-256 in the forecast line; a7c40f85 or later), one call a
  machine, `--commit <merge commit> --arms B3,B1 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 100
  --item-minutes 20`, the staged items of TO_FILL 4; pin and lock: TO_FILL 4 (light_remote 749f25de, pin 56eedc87,
  install.lock 2e585327 unless changed).
- m1 _41 to _47, m2 _48 to _54, 60 s apart (rule 27, at most 2 machines; D-1232 at most 4 loop machines in all; the
  addendum: the ContraDoc run launches only while 2 or fewer machines run). A guard reading (spend, running machines,
  running caps) is written before the launch.
- Per machine: guard forecast 90/60 x 1.29 x 1.3 = 2.5155 USD, cap 3.7733; deadline 165.5 minutes; longest follow 12 +
  100 + 45 + 4 = 161; results back at most 12 + 100 + 45 + 1 = 158 minutes after its launch_intent.
- T0 = m1's launch_intent ledger time. A machine whose launch_intent is later than T0 + 5 minutes is not part of the
  run, and N falls to 7 (m1 alone) with a note; m1 not launched: no run, restart allowed.
- Read time: T0 + 170 minutes (m2 at most T0 + 5, back at most T0 + 163). At the read time the lead copies the session
  entries of _41 to _54 only, as they stand, to role B, which scores once.
- The cloud arm runs after N is fixed (the start file's n_fixed.txt), judge_reason, on the set file of TO_FILL 4, cap
  3.0 USD; its replies are read at the same read time.

## 7. Cost basis, forecast and cap

| Step | What | Realistic worst USD | Cap USD |
|---|---|---|---|
| 0 | role B staging, set file, cloud prompts | 0 | 0 |
| 1 | full gate G2 at the merge commit on one A10 (the addendum's "staging and re-seal" row, D-1238 gate run 1.419) | 1.50 | 1.50 (TO_FILL 8: minutes cap) |
| 2 | B3 and B1 on N 14, two A10 | 3.55 | 7.55 (2 x 3.7733) |
| 3 | cloud reference, 14 calls (API, own ceiling) | 0.30 expected, plan worst TO_FILL 6 | 3.0 |
| Lambda total | | 5.05 | 9.05 |

Basis of the step 2 realistic worst: per machine overhead 16.5 minutes (before the remote at most 5.6, remote set-up
at most 7.65, download 0.2, termination at most 2.9; model prereg 12.2) plus 7 x 9.44 = 66.1 minutes, 82.6 billed
minutes, 1.78 USD a machine. Controller bound 12 + 100 + 45 + 4 = 161 minutes, 3.46 USD a machine (6.92); hard bound
(cap less the 10-minute reserve) 3.56 (7.12). On the unscaled 6.29 basis the expected is about 60.5 minutes, 1.30 a
machine (2.60). Every figure assumes up to 60 pairs and 120 JUDGE calls a document.

Money: hard limit 750 USD (D-1164), held by the guard, watchdog and reaper. The addendum (5cb6433b) plans 739.39
before the live session at realistic worst with this run at 7.55 plus 1.50; this run stays inside both rows. Each
launch is under the 50 USD step pre-approval (D-1127). If a guard reading at launch time would pass 750 this run
waits; the live session is sized after it (D-1255 (4)). Nothing heavy on the laptop (rule 25).

## 8. Who scores, and the pins

Role B, once, at the read time (the lead opens no reply or interim score before it), from a scorer bundle at the
merge commit or a named scorer commit: rows_capture.py, fallback_read_v2.py, newpools_read.py with a new reading for
cd_fresh_60_n41_14, quote_read.py, a cloud_rows_capture copy taking that reading, cd_fresh_paired.py, cd_fresh_classes.py,
budgeted_score.py (a668d50f), gate_score.py, the D-920 coverage scorer and the no-space count reader. Each with blob
SHA-256: TO_FILL 7. The lead takes figures only from role B's hand-back.

Gate line beside every figure: "gate G2 at <merge commit>: <failing set>" if step 1 ran (TO_FILL 8); otherwise "single
checks only at <merge commit> (840 to 843, 546, 809 to 816, 495 to 499; 325 its known red); no full gate", said plainly.

## TO_FILL before FINAL

1. The D-1277 merge commit and tree on the lead branch (after Opus check 1's fixes; after 8ecf0b7f), and its version
   label "new Shimmer <commit>".
2. (a) config/semantic_thresholds.json SHA-256 at that commit; (b) config/passage_pairs.json SHA-256; (c) the config
   keys and values of fixes (2), (3) and (6), the split stamp field and the per-document no-space cut count field on
   the saved rows.
3. Role B's counts for cd_fresh_60_41 to _54: positive and negative, by tier (no label to the lead beyond counts);
   the floors from them; `--expect-counts`.
4. Staging at the merge commit: staged folder, staged_digests and passes SHA-256, the set file of the 14 (set_ids and
   b1_prompts SHA-256, four id-list pins), the config/cloud_reference_sets.json entry with its decision id and check
   339 run alone, the light-path pin and install lock.
5. Pins at the merge commit: quote_read.py (from config/shimmer_system.json), b1_prompt.json, and each arm's not-sure
   form.
6. API credit left at launch, the causal cloud read's actual spend, the cloud plan's worst case, the deprecation
   reading date.
7. Scorer blobs: rows_capture.py, fallback_read_v2.py, newpools_read.py (new reading), cloud_rows_capture copy,
   cd_fresh_paired.py, cd_fresh_classes.py, the D-920 coverage scorer, the no-space count reader, with their fixture
   check lines.
8. Whether G2 runs (minutes cap, start file) or the single-check gate line stands.
9. The two blind Opus reviews and their answers; this file's SHA-256 and commit in DECISIONS as
   "CONTRADOC_NEWSHIMMER_PREREG FINAL sha256 <hex>"; T0, the read time and the forecast line are launch-time values
   written into DECISIONS at the launch.
