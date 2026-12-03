# ContraDoc on never-read documents, three arms: pre-registration (FINAL, 2 December 2026)

Status: FINAL (2 Dec 2026 18:34 +0300, before any launch and before any reply; TO_FILL 1 to 8 filled, the two blind
Opus reviews answered by D-1214 and D-1220, item 7's table; this file's SHA-256 and commit go into DECISIONS as
"CONTRADOC_FRESH_PREREG FINAL sha256 <hex>"; T0, the read time and the forecast line are written there at the
launch). Was DRAFT until this line. Written 2026-12-02 by a lead helper under D-1179 (Seckin 13:45 through G-20261202-1347: "ContraDoc'u
iyileştirilmiş Shimmer'da bir daha koşsak, yalın ve bulutla beraber, yeni sette."). Modelled on
docs/loop/stages/KG_ABLATION_PREREG_20261202.md. Nothing launched, spent, drawn or read for this text. It becomes
FINAL when the TO_FILL slots (list at the end) are filled, two blind Opus reviews are answered, and its SHA-256 and
commit are written into DECISIONS together with the forecast line and the read time, before the first launch. It does
not delay attempt 4: every step here is free until the launch, and the launch goes after attempt 4's first wave.

## 1. The question, and what the pool allows

On ContraDoc documents that no arm has read, how do quote-checked Shimmer (D-1150, the default system), the bare model
(B1) and the cloud reference compare in binary accuracy per document? Same documents, same scoring, every arm.

The clean count (lead side, ids and counts only, no label opened):

| Count | Documents | Source |
|---|---|---|
| ContraDoc pool | 891 | external/s05/NEWPOOLS_20261201/contradoc/ContraDoc.json, SHA-256 def2213b8c6314353614ddadd0c8bbefeb883a2ccd4ebfcacacf10e8754e158c |
| Directly in a set (read or drawn) by 1 Dec | 696 | role B, NEWPOOLS_DRAW_RESULT.md (counts.json 511e3e85, sets.json 41ecec17), choices item 1 |
| Never drawn, sibling in a source group of a drawn D-S100 gate document | 98 | same |
| Never drawn, flagged near-copy by the D-S100 leakage check (exact, 8-word runs or cosine 0.86 against development and the fingerprint parts) | 97 | same |
| Clean: never drawn and never flagged | **0** | same: "ContraDoc is exhausted: 0 documents are drawable" (units_after_exclusion 0) |

Every set the order names (development 60 = np_cd fresh60, which role B placed wholly on the development side on 1 Dec;
beta validation 34 and its 6 removed; alpha 8; development 15; the gate claim and quick sets; BDRAW1, fix1 to fix3,
TRIAL40, BUNT) is inside the 696. No ContraDoc document has been drawn since (AL1 draws SEM-TAB only).

So the strict answer is 0 clean documents. The only never-read documents are the 195 near-copies, and they are near
copies of documents that were read or tuned on. This pre-registration therefore measures on those, under a fixed label,
as the lead decided (D-1184):

- Tier 1 first: the 98 group siblings (never drawn, never flagged by the leakage check).
- Tier 2 only to fill: the 97 leakage-flagged documents.
- A tier 0 (clean) document, if role B's fresh recount finds any, always comes first.

Label on every figure: "never read by any arm, but from the same ContraDoc source groups as read documents (tier 1) or
flagged near-copies of them (tier 2): not a held-out claim". Each figure is also shown split by tier. The direction of
the risk is stated: the review pipeline's rules and prompts were developed on development documents, so a near-copy set
can favour Shimmer and its pipeline part; the cloud reference was never tuned on them.

## 2. The set

Drawn by role B with the committed script tools/cd_fresh_draw.py (commit 9ec52ac1, blob SHA-256
32dcb1ea2acbdfb19124bedbf79e327628a6a307592cd090e55a871dcc4af6e3; fixture checks tools/cd_fresh_draw_checks.py
fe310bdc265b8e18a4c0bf90e9f650969c04a6cfc2f799e88ba393df0493b528, 19 checks, the text-hash rule neutralised fails 3,
restored all clean), seed 20261202, size 60, `--one-per-group`:

- Used list: role B builds it from its own records: every ContraDoc document in any set or arm (the 696, with every
  source list of NEWPOOLS_DRAW_RESULT.md and anything since), never from the lead.
- Overlap check by ids and by normalised text hash (lower-case, whitespace collapsed, SHA-256, the NEWPOOLS rule): a
  candidate whose text equals a used document's text is dropped. The pinned set files (np_cd fresh60 0660c3b7, beta
  contradoc_val34 27ddebf2, the frozen claim b0a942ad and quick 0127b080 sets) must lie wholly inside the used list, or
  the draw refuses.
- Order: tier, then SHA-256 of "D-CDFRESH-20261202 contradoc <id>". One document per source group. Balanced 30 and 30
  where the pool allows; if one label runs short the other fills.
- Counts beside (never an exclusion): per tier, candidates sharing a source group with a used document, and candidates
  at 8-word shingle containment of at least 0.5 against a used document.
- N is what the draw gives, at most 60. If N is below 20, the run is not launched and the power note of section 5 is
  the outcome; the money is released.

Staging as NEWPOOLS did (REQUEST_ROLE_B_NEWPOOLS_BUNDLES CD_FRESH60 group and REQUEST_ROLE_B_NEWPOOLS_CLOUD_PROMPTS):
one keyless bundle a document at e9cccd28 (tools/stage_workload.py, STAGE-A), b1/items.json, the cloud held layout and
`cloud/<set>/set_ids.json` in gate_score.set_items' contradoc shape; set name `cd_fresh_<N>` (TO_FILL 3). Request:
docs/loop/stages/drafts/REQUEST_ROLE_B_CONTRADOC_FRESH_DRAW.md. The set is sealed on a rented machine (ROUTE-S-A),
planned at e9cccd28 under tag v1.0-beta-freeze-2, as NEW_CD_FRESH60 was.

## 3. Arms and composition (D-1150, rule 22)

| Arm | What |
|---|---|
| (d) quote-checked Shimmer, the headline | B3 at e9cccd28 on the N documents composed with B1 on the same documents by quote_read.build_quote_arm (dab9b6f4) through fallback_read_v2 (195b5ceb), as shimmer_system declares (system_read.py composes by the same rule, D-1156) |
| B1, bare model | B1 at e9cccd28, the pinned B1 prompt unchanged, same documents, same session |
| cloud reference | the fresh60 cloud reference unchanged (config/cloud_reference_sets.json, D-1124: same model alias read live, prompt form judge_reason and scoring); a new declared set entry for this set only (TO_FILL 4) |
| pipeline alone | B3 without composition, shown beside, never the headline |

No plain Shimmer run (rule 22); no frozen plain figure exists on this set, and the table says so. Alpha line beside
every figure: ContraDoc 0.875, 7 of 8 items, Wilson 95 percent [0.529, 0.978] (rule 19). Fixed sentence beside the (d)
figure: "Selected on these test sets, after their results were seen; it is at the bare model's level, not shown above
it, and part of its answers are the bare model's." Beside it the kept and taken counts as quote_read prints them.

Retry rule (rule 21 point 4): no arm is retried. A document with no reply in an arm, a cap kill or a missing run counts
F in that arm. The same for all three arms. (In part superseded by D-1214, section 12.2: a document the run window's
STOP never started is reported as never run, not F.)

## 4. The bar and the outcome words, written before any number

Primary measure: binary accuracy per document at full coverage (an abstention, empty, refused or unreadable answer
counts wrong), cluster = document (one per source group, so documents are independent groups).

Three paired comparisons, each with a paired percentile bootstrap over the N documents (2000 draws, seed 20261202, 95
percent) and an exact two-sided McNemar on the discordant documents, by the paired script of TO_FILL 5
(benchmark/baselines/cd_fresh_paired.py; the fresh60 line "-3.33 points [-13.33, +5.00], McNemar 3 against 5, p 0.73"
came from the NEWPOOLS_AFTER script, kept only as that earlier line's provenance): (d) against B1, (d) against cloud,
B1 against cloud.

Outcome words, one per comparison, checked in this order:
1. "not a reading": role B's read STOPs (one re-placement allowed for a mechanical fault, before any figure), or any
   chunk ran on a machine type other than gpu_1x_a10, or a run's plan.json commit is not e9cccd28 (D-1214 adds: or a
   chunk is not back by the read time; the faults are listed mechanically from run metadata, figures still shown;
   section 12.2).
2. "X above Y on this set": interval lower bound above 0 and McNemar p below 0.05.
3. "X below Y on this set": interval upper bound below 0 and McNemar p below 0.05.
4. "no difference shown": otherwise.

One look: the words are fixed once at the read time (section 6) on all N documents; entries finishing later are shown
on a separate line "after the read time, not part of the outcome" (rule 13).

Rule 20: every arm gets a number; a gate line (coverage, F counts, cap kills, late items, the tier split, the
near-copy counts of section 2) stands beside each figure, never in its place.
Rule 21: budgeted accuracy BA = C/(N - min(A, 0.05N)) per arm through benchmark/baselines/budgeted_score.py
(a668d50f), seed 20261202, with coverage, selective accuracy, escalation rate, strict accuracy, effective reliability and
F rate beside it; F never uses the budget; the same "not sure" option and budget for every arm, the cloud included.
Excess abstentions go to the AI panel's blind batch (D-1149). These are first scores under rule 21, not post hoc.

## 5. Power, said in advance

A two-sided exact McNemar reaches p below 0.05 only at 6 discordant documents against 0 (p 0.031) or 8 against 1
(p 0.039). The smallest visible difference is therefore at least 6/N:

| N | Smallest visible difference (6 against 0) | With some reverse discordance (8 against 1) |
|---|---|---|
| 20 | 30 points | 35 points |
| 40 | 15 points | 17.5 points |
| 60 | 10 points | 11.7 points |

On fresh60, (d) and B1 differed by 3.3 points (3 against 5) and the cloud stood about 10 to 13 points above both. So at
N 60 a cloud gap of that size is at the edge of what can show, and a (d) against B1 gap of a few points cannot show:
"no difference shown" is the expected word there. That is a limit of the set, not evidence of no effect. Below N 20
nothing short of 30 points can show, so no run is made (section 2).

## 6. Machines, chunks, time and read time (light path, A10 only, 1.29 USD an hour)

NEWPOOLS per-document time (output/light_runs/NEW_CD_FRESH60_logs2, chunk_01.log): 10 documents, B3 and B1 both, in
4231 s remote of which 459 s set-up, so about 6.3 minutes a document for the two local arms, 79 minutes billed in all.

(Superseded by D-1214: 10 documents a machine, `--hold-minutes 90 --run-minutes 90 --item-minutes 20`, waves of at
most 3, 60 s apart; section 12.2. The text below records the earlier plan.)
N documents in ceil(N/20) contiguous chunks of the sealed order (light_run.split_ids), one A10 each, `--types
gpu_1x_a10` alone, `--arms B3,B1`, `--hold-minutes 150 --run-minutes 140 --item-minutes 20`. At N 60: 3 machines, one
wave (rule 27: at most 3 requested at once; any fourth machine 60 s later). Expected 20 x 6.3 = 126 minutes plus about 8
minutes set-up. Logs output/light_runs/CD_FRESH_logs, session output/light_runs/CD_FRESH_session. The cloud arm runs
in parallel through the cloud reference path (about 2 calls a document, as on fresh60's 120 for 60).

Read time: T0 plus 160 minutes, T0 the first launch's timestamp (kept by D-1214 on the measured basis of 12.2; T0 is
m1's launch_intent ledger time). At the read time the lead copies the session as it
stands to role B, which scores once (rule 15 dated exception as in the KG pre-registration, section 6 there).

## 7. Cost forecast and cap

| Step | What | Forecast USD | Guard forecast | Cap USD |
|---|---|---|---|---|
| 0 | role B draw, staging, cloud set | 0 | 0 | 0 |
| 1 | seal on a rented machine (ROUTE-S-A) | 0.6 | 0.8 | 1.0 |
| 2 | B3 and B1 on N 60, 3 A10 x about 134 billed minutes | 8.6 | 11.2 (x 1.3) | 12.0 |
| 3 | cloud reference, 120 calls (fresh60: 120 calls, 2.1752 USD) | 2.2 | 2.9 | 4.5 |
| all | | about 11.4 | about 14.9 | 17.5 |

Each step is under the 50 USD step pre-approval. Money: hard limit 750 USD (D-1164). Spend before the 13:16 launch was
about 667.7; D-1171 put the expected total at about 705 and about 742 at every cap. This run adds about 11.4 expected
(about 717 in all) and 17.5 at its cap. At every cap it fits under 750 because the KG run's cap (15) is released by
D-1170 (D-1184); the forecast line at launch shows it, and if a later forecast would cross 750 this run, the latest
item, waits (D-1164: the latest item is cut first). No API spend other than the cloud arm. Nothing heavy on the laptop (rule
25): the draw is a small standard-library count on role B's side; runs, seal and cloud calls are rented or API.

Hours: draw and staging about 45 minutes (role B, free); seal about 35 minutes; runs about 2.3 hours; read and score
about 15 minutes: about 4 hours from the draw's placing to the figures. Earliest launch: after attempt 4's first wave
(about 15:30) and after this file is FINAL; realistically about 16:00, read about 18:40, figures about 19:00.

## 8. Who scores

Role B, once, at the read time (the lead opens no reply or interim score before it): rows_capture.py (54b7d954) with
fallback_read_v2 (195b5ceb) through newpools_read.py (e2b8ba29, was b99a3b9e; section 10) quote read on role B's plan for this set, the cloud
arm by the fresh60 cloud scoring (judge_reason), the paired script of TO_FILL 5, budgeted_score.py (a668d50f) per arm,
the tier split and the gate lines from run metadata only. The lead takes figures only from role B's hand-back.

## 9. Dated addition, 2 Dec 2026 15:22 +0300 (D-1195), written before any figure exists

Nothing has been launched or sealed, and no reply exists for this set. Role B's draw (CDFRESH_DRAW_RESULT.md, 14:12)
gave 60 documents: tier 1 50, tier 2 10, tier 0 none, 60 different source groups, labels 53 positive and 7 negative
(counts as role B printed them), staged as cd_fresh_60_01 to _60 in a sealed order by SHA-256 of the staged id
(manifest MANIFEST_CDFRESH.json b572027690d0db641fd5279f0435ab9bcc7871005b291d77ab14d1b147dd4f61, set_ids.json
db9f030b31abcb4243f34f16e622004855749366f5e15dff639889808c1faf4c, staged index cfba6d87). Where this section and
sections 2 to 7 differ, this section holds.

9.1 Size rule (replaces "N at most 60" of sections 2, 5 and 6). The run uses the first N bundles of the sealed order:
N 20 (cd_fresh_60_01 to _20) at base, on one A10; N 40 (adding _21 to _40 on a second A10) only if [the machine
counts are superseded by D-1214: N 20 on two A10, N 40 on four, 10 documents each; N is chosen by PLAN_750 rules (a)
and (b) on the guard's reading after attempt 4's machines have ended, rule (c) void; section 12.3] the launch rules of
docs/loop/stages/drafts/PLAN_750_20261202.md section 4 admit both machines at the same launch, the two launched 60 s
apart (rule 27). N is fixed by what is launched, before any reply exists, and never grown after a launch. Documents
_41 to _60 are not run and stay unread. Role B states the class split of the chosen N beside every figure.

9.2 Smallest visible difference at these sizes (section 5 unchanged): 30 points at N 20, 15 points at N 40. Both are
pilot readings; "no difference shown" is the expected word for every comparison.

9.3 (Superseded by D-1214, section 12.2: the basis "20 x 6.3 + 8 = 134 minutes" left no room for a slow chunk
inside the run window and the read time; the figures below record the earlier plan, except the cloud cap 3.0, which
stands.) Machines and guard figures, per machine (plan item 2; money model of the plan's section 1): `--types gpu_1x_a10`,
`--arms B3,B1`, `--hold-minutes 150 --run-minutes 135 --item-minutes 20` (the item limit stays 20, D-1195). The guard
counts a forecast of 150 x 1.29/60 x 1.3 = 4.19 USD and a cap of 6.29 USD per machine. Controller bound: start-up
12 + run 135 + late wait 45 (20 x 2 + 5) + termination 4 = 196 minutes, 4.21 USD. Expected about 20 x 6.3 + 8 = 134
billed minutes, about 2.9 USD a machine.
- N 20: one machine, cap 6.29, bound 4.21, expected about 2.9.
- N 40: two machines, cap 12.58, bound 8.43, expected about 5.8.
- Seal (9.6): one seal of 120 bundles (60 B3, 60 B1) on one A10, forecast 48 minutes, guard 1.342 USD, cap 2.012
  USD (launch.py preflight seal, 15:25), above the plan's 1.68, which assumed fewer bundles. Sealing all 60 keeps the
  sealed order whole; only the first N are run.
- Cloud: one call per document under the D-1195 wording ("N calls"), cap 3.0 USD at either size. Note: the fresh60
  cloud reference made 2 calls a document (120 for 60). If the cloud path makes 2 calls a document here too, the call
  count is 2N; the money cap 3.0 holds either way (fresh60 cost 2.1752 for 120 calls, so 2N calls at N 40 is about
  1.45 USD).
These replace the table of section 7. The give-way order of the plan applies: the second machine (N 40) is the first
item to shrink.

9.4 Read time, per size (the reasoning superseded by D-1214, section 12.2; T0 plus 160 and the T0 plus 5 rule
stand, T0 now m1's launch_intent ledger time). T0 is the first ContraDoc machine's launch timestamp. N 20: T0 plus 160 minutes. N 40: T0 plus
160 minutes as well, since both machines are launched within 60 s of each other at the same launch; a machine
launched later than T0 plus 5 minutes is not part of this run. The cloud arm's replies are read at the same read time.

9.5 Class imbalance, said before any figure. The draw is 53 positive to 7 negative, so plain accuracy, the primary of
section 4, is easily matched by a system that always answers "contradiction". The primary stays exactly as
pre-registered (binary accuracy per document, full coverage, the three paired comparisons and their words). Beside
every accuracy figure, never in its place, role B computes from counts and prints for each arm:
- the chosen N's label counts (positive, negative);
- per-class accuracy: recall on positive documents and recall on negative documents (each with its own count, for
  example "1 of 2");
- balanced accuracy, the mean of the two recalls;
- the majority-class floor: the accuracy of always answering the majority label of the chosen N (its majority share),
  and the minority floor (always answering the other label);
- the confusion counts behind them (true and false for each class), unanswered counted F as in section 4.
At N 20 the negative class may hold only one to three documents (superseded by D-1214: the counts are known, 16 and 4
at N 20, 34 and 6 at N 40; section 12.7), so the negative recall and the balanced accuracy are
shown with their counts and called too small to read alone. An arm at or below the majority floor is said to be so in
one plain line beside its figure. No outcome word of section 4 changes on these figures.

9.6 The seal comes before FINAL and before any machine. Folder external/s05/CD_FRESH_60, built from
NEW_CD_FRESH60's launch folder (build.py, make_plan.py, launch.py, prepare.cmd, passes_b1.json, the inputs), staged from
role B's CDFRESH_DRAW hand-back, sealed on a rented machine (ROUTE-S-A) planned at e9cccd28 under tag
v1.0-beta-freeze-2. Its plan.json, staged_digests.json and seal_request.json SHA-256 go into TO_FILL 6.

9.7 Label on every figure (D-1195): "pilot; never read, but near-copies of read documents in the same source groups,
not a held-out claim; positives 53 of 60 in the draw, so accuracy alone is misleading; per-class figures beside it."

9.8 Role B's draw deviation is accepted (D-1195): the pinned check ran on source-id files built from role B's private
maps, since the request's pinned files carry bundle ids; the pinned files do not enter the selection. The frozen claim
and quick set files were not on role B's side; the D-S100 gate list (270) stood in for them.

## 10. Bound items (written 2 Dec 2026 15:26 +0300, before the seal and before any reply)

- Bound commit e9cccd287d64a628b7b1bc546bc901fdcb00941c (tag v1.0-beta-freeze-2 points at it), tree
  cd09dac873aad5b540b7e63f71d7682817a93687. Both local arms (B3 and B1) run this commit; no variant
  (config/sealed_set_variants.json is not used).
- Seal folder external/s05/CD_FRESH_60 (copied from NEW_CD_FRESH60; only its seal step is used, no admit, no parts):
  build.py d4ce9eba293eb180f3c321b22262c79a02f95b2787d7fc3db272a3f53f1b4a9c (staging from a clean detached worktree of
  e9cccd28, because the main checkout's benchmark/baselines/b1_prompt.json has moved on since, 56dfb873), launch.py
  0cb453937278bae9b5a0b42d5b8cdcf521ee566d39b4fda4a1a53536de4f571e, make_plan.py
  fe66de4812476c7b72590a27d94f0af8abe9513b8a4523eaf936f1833c8cc789; staged_digests.json
  02764d1c29234b0cf48bdea359921754d1e6d658415ac324071358ce0ed1b780 (60 bundles staged from role B's manifest
  b5720276); plan.json 4cf36e9ba33ba1b20ff5415649a6f611c2bc9b3cb269fb0e0cb9492e3c0ee98c. The seal request's SHA-256
  is added in TO_FILL 6 once written.
- Runner: tools/loop/light_run.py at the lead tip of the launch, its blob SHA-256 written in the forecast line; it
  runs the bound commit's sealed set items only (light_run.sealed_set_items against the seal request).
- Scorers: rows_capture.py 54b7d954, fallback_read_v2.py 195b5ceb, newpools_read.py
  e2b8ba296885f28d7a61e28340ee3f7100b71576320cc06cff1ee4e9fd1e861f (lead commit 04143467, readings np_cd_first20 and
  np_cd_first40; was b99a3b9e, see the dated line below), config/cloud_reference_sets.json
  63933df58408f7935f17f9587641664ca9cd875291de8e2c5192ff214c8ca68a (read at call time by gate_score.declared_set),
  quote_read.py build_quote_arm dab9b6f4, budgeted_score.py a668d50f, cloud_rows_capture.py 206229a4 (the cloud arm's
  rows); the paired script of section 4 is benchmark/baselines/cd_fresh_paired.py 1ebb9091 (TO_FILL 5). [The pins
  cloud_rows_capture.py 206229a4 and cd_fresh_paired.py 1ebb9091 are superseded by D-1214: 206229a4 pins the old
  reader b99a3b9e and 1ebb9091 refuses the contradoc set file's shape; the new pins are in section 12.1.]
- Dated line, 2 Dec 2026 17:40 +0300 (D-1211, before any reply): the scorer pin of newpools_read.py moves from
  b99a3b9e (commit 6d37079d) to e2b8ba29 (commit 04143467), here and in section 8, because b99a3b9e binds np_cd to
  newpools_cd_fresh60 (60 documents) and gate_score.declared_set refuses a first-N set file under it (TO_FILL 5,
  "left open for the lead"). The new bytes add reading np_cd_first20 (set cd_fresh_60_first20) and np_cd_first40
  (set cd_fresh_60_first40), both copies of cd with document clusters as np_cd, beside al1_sem (fce41a2e, D-1209);
  np_cd, np_st and np_sem are unchanged, and gate_score.py, beta_read.py, fallback_read.py and quote_read.py are
  byte-equal to 6d37079d. Role B reads the local arms (quote read through rows_capture.py) and the cloud arm with the
  reading of the launched N and that N's set file, so the local and cloud rows carry the same item ids for
  cd_fresh_paired.py.

## TO_FILL before FINAL

1. FILLED (D-1184, lead, 2 Dec 2026): run on the 195 near-copies, tier 1 first and tier 2 to fill, up to N 60, with
   the fixed label of section 1 on every figure. The KG run's cap (15 USD) is released by D-1170, so this run fits
   under 750 at every cap.
2. FILLED: tools/cd_fresh_draw.py and tools/cd_fresh_draw_checks.py in commit 9ec52ac1b288c61de85eb75f7376ec50a54b17cf.
3. FILLED (section 9): role B's draw, 60 drawn (tier 1 50, tier 2 10), labels 53 and 7, set name cd_fresh_60,
   manifest b5720276, set_ids db9f030b, staged index cfba6d87; N 20 or 40 by the rule of 9.1.
4. The cloud set declaration (config/cloud_reference_sets.json entry, set_ids SHA-256) and the cloud forecast line.
   PARTLY FILLED (2 Dec 2026 17:14 +0300, before any reply): the entry is drafted, not declared:
   docs/loop/stages/drafts/CLOUD_REFERENCE_SETS_CDFRESH_ENTRY_DRAFT.json (commit 32e86b8f, blob SHA-256
   a8225406319dc0d0839ece636d5ab8b74f1502b658da89bc9452b6dfbaeb8a6f), contradoc, judge_reason only, in a 20 and a
   40 form. Not determined yet: gate_score.declared_set takes only a set file whose counts equal the entry's, and the
   cloud run sends every document of its set file, so the cloud arm on the first N (9.1, "N calls") needs a set
   file of exactly cd_fresh_60_01 to _N (role B's set_ids.json db9f030b holds all 60), built by role B through its
   bundle-to-id map with its held layout and prompts, and that file's four id-list pins (both forms, document and
   item ids) from role B's manifest; N is fixed at launch. When those exist the lead pastes one entry, adds the
   decision id, updates cloud_reference_checks.py's expected set names (as cd05a567) and runs check 339 alone
   (191 of 191 at 17:12 on the unchanged config). Cloud forecast line: judge_reason, N calls, cap 3.0 USD, expected
   about 0.36 (N 20) or 0.73 (N 40) at fresh60's 0.0181 a call (2.1752 for 120); text in
   CD_FRESH_LAUNCH_STEPS_20261202.md section 4.
   FILLED (D-1211, 2 Dec 2026 17:40 +0300, before any reply): role B's hand-back REQ-CDFRESH-CLOUD-SUBSET-20261202
   (17:31, MANIFEST_CDFRESH_CLOUD_SUBSET.json 603ee7921364a27b9dab8ed65406499292cb624f5da9a3d9dd346aa07aa3c518, token
   counts a7f84007, documents 41 to 60 in neither subset) gave both forms, so both are declared in
   config/cloud_reference_sets.json at lead commit 04143467 (file SHA-256 63933df5, decisions list ends D-1211), and
   the one of the launched N is used:
   - cd_fresh_60_first20: contradoc, 20 documents, 20 items (cd_fresh_60_01 to _20; 16 positive, 4 negative as role B
     counted), set_ids.json SHA-256 51b319269d00a98dd7facd964f40f36c737aab6d8a5dcdf3b1add27c85805219, b1_prompts.json
     9075d316982f8dfd7c31681f7778ca72c3e840f4e43c63334c34e6d55b993f37 (40 prompts, 20 a group); pins document_ids
     joined 76b01930, lines 4b9ce5bc, item_ids joined 2d8babfa, lines d8425a82; reading np_cd_first20.
   - cd_fresh_60_first40: contradoc, 40 documents, 40 items (_01 to _40; 34 positive, 6 negative), set_ids.json
     SHA-256 c741126d5e1ecc2dfea6dc69a0c30eb3d8a88ceddcf88e14e61751b8c9ef1edc, b1_prompts.json
     e00538bb0cb3c28faf79e0b1808e4785c5149f6a24b83549d445f17f4d4b7e57 (80 prompts, 40 a group); pins document_ids
     joined 792a5c8f, lines 23255e83, item_ids joined 7d4d23b3, lines f72ac619; reading np_cd_first40.
   The lead recomputed the eight pins from the delivered set files with gate_score.set_items and id_list_digest (all
   equal to the manifest) and ran gate_score.declared_set on them with the shipped config: each accepted under its
   own name, refused under the other name and under newpools_cd_fresh60 by count. cloud_reference_checks.py's
   expected set names gained both; check 339 alone PASS (191 of 191 cloud reference proofs), check 817 PASS,
   newpools_read_checks.py all 120 checks clean. The cloud forecast line is the one above (judge_reason, N calls, cap
   3.0 USD).
5. The paired script path and blob SHA-256 used for the NEWPOOLS_AFTER fresh60 line. FILLED (2 Dec 2026 17:14
   +0300, before any reply): role B's NEWPOOLS_AFTER call 7a ran benchmark/baselines/newpools_read.py `quote read`
   (b99a3b9e5f9ae3217acc36c02193d8f9d91bf6386e33db1fdcca944fc97ea9dc) from scorer commit
   6d37079d59653edb585f1a08b9936d4fa73ce605; the "-3.33 points [-13.33, +5.00]" interval is
   fallback_read.paired_difference (benchmark/baselines/fallback_read.py
   21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa: BCa paired cluster bootstrap, beta_read.py
   eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67 resamples 10,000 and seed 20261109, 95 percent)
   and "McNemar 3 against 5, p 0.73" is quote_read.py (dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc)
   through fallback_read.mcnemar_exact; all four blobs are unchanged at lead commit 100faba0. Open for the lead,
   before FINAL: (i) section 4 states a percentile bootstrap of 2000 draws, seed 20261202, which is kg_paired.py's
   (cafd29d3), not this script's (BCa, 10,000, seed 20261109); (ii) this script compares arms with B1 only and its
   pinned fallback_read reads ContraDoc as FLAG and CLEAR, so on np_cd it gave (a) and B1 alone (NEWPOOLS section 23):
   it gives neither (d) against B1 on ContraDoc nor any comparison with the cloud arm, and kg_paired.py pairs one
   arm off and on, not two arms; no committed script reads the (d), B1 and cloud rows of this set pairwise. Section 4's three comparisons need the lead to name (or have written and
   pinned) the script that reads them.
   Comparison script, FILLED under D-1208 (2 Dec 2026, before any reply; the script's pin 1ebb9091 and its call below
   are superseded by D-1214, section 12.1): kg_paired.py (cafd29d3) does not read
   these rows unchanged (it pairs one arm off and on across two files, and needs reason and reading on every row,
   which cloud_rows_capture.py 206229a4 rows, {item_id, arm, outcome C/W/A/F, gold, benchmark, group}, do not carry).
   Section 4's three comparisons are read by benchmark/baselines/cd_fresh_paired.py, commit 3abdf7af, blob SHA-256
   1ebb9091a14cf2cd32822785bf29751fc100bda2438f48baa30b428e97cdde76, with fixture checks
   benchmark/baselines/cd_fresh_paired_checks.py 78d05b93d717871be096f88134d4bc70245b7e2e803141849b2087f9b3d8b8d5
   (imports kg_paired.py cafd29d3 to prove the same resampling; 29 checks on invented rows; McNemar forced to 1 and
   the same-documents check removed each fail; restored "all checks ran clean (29, both neutralised failed,
   restored passed)"). It takes --local (rows_capture.py 54b7d954 rows: d_quote_fallback for (d), b_b1 for B1; a
   row is right only when its reason is "correct") and --cloud (cloud_rows_capture.py rows of one arm, default
   e_cloud; right only on outcome C), refuses (exit 4, nothing written) when the three arms do not hold the same
   documents, when N is not --expect-n, when the documents differ from --set-ids, on a row of another reading, a
   duplicate or an incomplete row; documents in --missing-d, --missing-b1 or --missing-cloud are set F (section 3);
   each comparison X minus Y in points, 95 percent percentile bootstrap over the documents (2000 draws, seed
   20261202, kg_paired's resampling), exact two-sided McNemar, and section 4's words in its order ("not a reading"
   only when role B passes --not-a-reading with the reason from run metadata; "X above Y on this set", "X below Y
   on this set", "no difference shown"). Role B's call: `py -3.12 -X utf8 cd_fresh_paired.py --reading <READING>
   --local <ROWS_LOCAL> --cloud <ROWS_CLOUD> --expect-n <N> --set-ids <FIRST_N_SET_FILE> [--missing-...] --out
   <OUT>`. The NEWPOOLS_AFTER script (newpools_read.py quote read with fallback_read.paired_difference, BCa 10,000,
   seed 20261109) stays only as the provenance of the earlier fresh60 line and is not used here.
   Left open for the lead (scoring path, not the script): newpools_read.py b99a3b9e binds reading np_cd to set name
   newpools_cd_fresh60, so gate_score.declared_set refuses a first-N cd_fresh set file under np_cd, for the local
   quote read through rows_capture.py and for the cloud read through cloud_rows_capture.py alike. A reading for
   cd_fresh_60_first20 or _first40 (a reader change and re-pin, or a pinned wrapper adding the reading) is needed
   before the read; the local and cloud rows carry the same item ids only when both reads use that same set file,
   and cd_fresh_paired.py refuses otherwise.
   Answered (D-1211, 2 Dec 2026 17:40 +0300): readings np_cd_first20 and np_cd_first40 in newpools_read.py e2b8ba29
   (commit 04143467); section 10's dated line.
6. The seal (plan.json, staged_digests.json, seal request SHA-256), the start files and their SHA-256. PARTLY
   FILLED (D-1206, 2 Dec 2026 17:08 +0300, before any reply): seal request
   external/s05/CD_FRESH_60/request/seal_request.json SHA-256
   26ed176495d5518a4ec98627505e0faf0f205aa153c714e58f6b5a2363f22771 ("seal request written and checked: 19 files, 120
   requests"; commit and job commit e9cccd287d64a628b7b1bc546bc901fdcb00941c); plan.json and staged_digests.json as in
   section 10. The start files: FILLED (2 Dec 2026 17:14 +0300, before any reply):
   docs/loop/stages/drafts/CD_FRESH_LAUNCH_STEPS_20261202.md (commit aa007f78, blob SHA-256
   9118ac4406e45ce2c4e68b3aa4bd9ff1b78adb89715be2987eb55fd785960d9f): `light_run.py run` at
   e9cccd287d64a628b7b1bc546bc901fdcb00941c, `--sealed-set external/s05/CD_FRESH_60 --session
   output/light_runs/CD_FRESH_session --arms B3,B1 --types gpu_1x_a10 --hold-minutes 150 --run-minutes 135
   --item-minutes 20`, pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json, logs output/light_runs/CD_FRESH_logs;
   start file A (N 20, m1 cd_fresh_60_01 to _20) and start file B (N 40, m2 _21 to _40 60 s after m1), each
   refusing while this file says DRAFT or seal_request.json is not 26ed1764, writing T0 and the read time (T0 + 160
   minutes). [The start files, the per-machine figures and the N rule of this item are superseded by D-1214: the
   steps file is rewritten (four start files, 10 documents a machine) and the money is in section 12.8; at caps
   attempt 4 is 52.57 under D-1210, so the 17:10 sums below are stale.] Per machine: guard forecast 4.19 USD, cap 6.29, controller bound 4.21, expected 2.88. A dry
   light_run.sealed_set_items check on the first 40 passed at 17:11 (40 rows, seal_request 26ed1764, no variant).
   N by 9.1: at the guard reading of 17:10 (spend 683.98, nothing running) PLAN_750 rules (a) 704.95, (b) 727.29 and
   (c) 741.35 all stay under 750 with both machines, so the rule gives N 40 at that reading; N is fixed only by
   the reading just before the launch (start file A if any rule fails). The .cmd SHA-256 of the one placed goes into
   the forecast line (item 7).
   FILLED under D-1214 (18:33): the start files are those of the rewritten launch steps
   docs/loop/stages/drafts/CD_FRESH_LAUNCH_STEPS_20261202.md (commit 7bdd8787, blob SHA-256
   6df410add139bef82d790d7f678046ce79e3791f321a484f4eb79c781a4654ca), N 20 on two machines and N 40 on four; the
   SHA-256 of the one placed is a launch-time value for the forecast line.
7. T0, the read time and the forecast line in DECISIONS; the two blind Opus reviews and their answers; this file's
   SHA-256 and commit. The reviews are answered by D-1214 (section 12). The FINAL line takes the form
   "CONTRADOC_FRESH_PREREG FINAL sha256 <the 64 hex of this file>", which the start files look for in DECISIONS.
   FILLED as far as it belongs to this file (2 Dec 2026 18:33 +0300, before any launch and any reply): T0, the read
   time and the forecast line are launch-time values, written into DECISIONS at the launch (T0 = m1's launch_intent,
   t0.json; read time T0 + 160; the forecast line of the launch steps, section 3), never into this file. The two
   blind Opus reviews (17:45 and 17:48; their findings as D-1214 records them, with the lines they cited) are each
   answered:

   | Finding (review, kind) | Answer | Where |
   |---|---|---|
   | cloud_rows_capture 206229a4 pins the old reader b99a3b9e: no cloud rows for a first-N reading (blocking) | new copy pinned to newpools_read e2b8ba29, readings np_cd_first20/40, judge_reason only; 206229a4 left for finished reads | D-1214 (1); 12.1; external/s05/CD_FRESH_60/score/cloud_rows_capture.py 6d572295, 17 checks |
   | cd_fresh_paired --set-ids reads a bare list (lines 96 to 102) and refuses the contradoc set shape (gate_score lines 161 to 162) (blocking) | ids through gate_score.set_items(path, "contradoc"); --set-ids required; the old reader as a neutralisation | D-1214 (1); 12.1; 9be45fde |
   | local rows may carry no reading key (cd_fresh_paired lines 72 and 84) (blocking) | all-or-none rule, command-line reading said so; role B: every stored row carries it | D-1214 (1); 12.1; 9be45fde; TO_FILL 8 |
   | timing basis 20 x 6.3 + 8 = 134 min (9.3) against a read time of T0 + 160 and a chunk of 4231 s: a late or slow chunk turns into "below cloud" words; results come back per machine only after DONE, STOP starts no new document (light_run 909 to 922, light_remote 338 to 341) (blocking) | 10 documents a machine, run 90 = 1.3 x the slowest measured basis + set-up, hold 90 by the deadline rule, read T0 + 160 covers the bound; a chunk not back makes every comparison "not a reading" (faults mode); STOP-cut documents never run, not F, pairwise n and time-cut counts, all-answered line | D-1214 (2), D-1220; 12.2; 9be45fde; launch steps |
   | launch order, N rule and T0 under attempt 4 (should fix) | after attempt 4's machines end; N by rules (a) and (b) only, (c) void; m1 not launched: restart; T0 + 5 drop; cloud after N fixed, judge_reason, cap 3.0 | D-1214 (3), D-1220; 12.3; tools/loop/cd_fresh_launch_gate.py fd068ceb; launch steps 5 and 6 |
   | launch steps lines 62 and 63 and TO_FILL 6 money sums stale (attempt 4 is 52.57 at caps under D-1210) (should fix) | recomputed per N after attempt 4; stale sums marked | D-1214 (2, 3); 12.8; TO_FILL 6 note; launch steps section 3 |
   | beta_read line 425: the 5 percent abstain floor drops a single cloud group, no cloud score (should fix) | figure from judge_reason whatever the floor says, unanswered F, floor result as a gate line | D-1214 (4), D-1220; 12.4; cloud_rows_capture 6d572295 |
   | class imbalance read from accuracy alone (should fix) | per-class recall, balanced accuracy, majority and minority floors, tier split, one pinned script | D-1214 (5); 12.5; cd_fresh_classes 846d2b5a |
   | arms may not share the not-sure option, so budgeted accuracy differs by form (should fix) | forms stated from the pinned prompts (B3 none, B1 and cloud 06be3f2d), printed beside each budgeted accuracy | D-1214 (6); 12.6; TO_FILL 8; cd_fresh_classes 846d2b5a |
   | text: class counts, floors, what a shown or unshown difference means, multiplicity, mechanical faults, tier make-up, superseded text, FINAL check in the start files (should fix) | 16/4 and 34/6, floors 0.80 and 0.85, the fixed sentence, one family at 0.05 uncorrected, faults mode, tier counts filled, superseded lines marked, start files check the FINAL SHA-256 line | D-1214 (7); 12.7; TO_FILL 8; launch steps 5 and 6 |
8. D-1214, open before FINAL: role B's counts-only answers (REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md: the row keys of
   rows_capture.py 54b7d954 and of the cloud rows on stored np_cd rows, rows for absent documents, the tier make-up
   of the first 20 and first 40, each arm's not-sure form at e9cccd28), written into 12.6 and 12.7; the new
   cloud_rows_capture copy placed on role B's side by its hash (12.1).
   FILLED (2 Dec 2026 18:33 +0300, before any reply; role B hand-back CDFRESH_PREFINAL_COUNTS, 18:17, D-1220 and the
   18:31 result line):
   - Local rows: rows_capture.py 54b7d954aa02f5069bfc0fcac0b7091388ee6e08f3dc20a930683ded31d80ecb on the stored np_cd
     rows (ROWS_NEWPOOLS_FULL_CD.jsonl 1a32ba7c88a9178454a937269be0c0975b9f213f09ddef03904342b23ee5464c, 240 rows,
     four arms of 60): keys arm, item_id, reading, reason on all 240, b1_reason and shimmer_reason on the 120
     c_fallback and d_quote_fallback rows; `reading` on every row and equal to the reading name, so the scripts' rule
     "all rows carry it" applies (the command-line rule stays for a file with none). A document with no run or reply
     gets a row: reason missing in a_shimmer and b_b1; in c_fallback and d_quote_fallback reason abstain (or
     outside_label_set) with b1_reason or shimmer_reason missing. cd_fresh_paired.py counts abstain and missing
     wrong, so it needed no change; cd_fresh_classes.py now takes such a fallback row as F, not A (12.1, commit
     846d2b5a). A never-run document's row is set aside by the never-run lists in both scripts.
   - Cloud rows: role B holds no ContraDoc cloud rows file; the new copy (12.1) writes `benchmark` = the reading on
     every row and a row for every set item (unanswered F or A by 12.4), proven on fixtures.
   - Tiers: 12.7. Not-sure forms: 12.6 (they differ: B3 none; B1 and cloud 06be3f2d).
   - The cloud_rows_capture copy reaches role B by its hash (6d572295) before the read time; it is a step of the
     read, like the pinned scorers of section 10, not a figure of this file.


## 11. Seal route change (D-1205, D-1206; written 2 Dec 2026 17:08 +0300, before any reply)

Replaces "sealed on a rented machine (ROUTE-S-A)" in 9.6 and the seal folder bullet of section 10 for this set. The
bound sealer at e9cccd28 refuses on its own tree's spend limit (D-1094, remaining 328), which today's committed spend
passes, and its preflight forbids editing that tree. The seal request was therefore written for source e9cccd28 from
the main checkout at lead commit 7cde69abb956da1c958e8fcba79ef54806673f04 with the same arguments as launch.py lines
471 to 474 (forecast 48 minutes, storage 0.5 USD, gpu_1x_a10, uncompared). The tooling's blob SHA-256 at that commit:
tools/seal_route_driver.py 4fd0c3eb5994ac8228329cc2560c0931b48c20652a767f83b576b0b5b46c9b85, tools/seal_route.py
9a8e54f2a3878ca2cf8dfecf78e5e02185afe76317ac79f724bf88511a5a23a7, tools/prepare_ordinary_final_run.py
07779bd44383ca9003c38a66492fdcb807f874a25d7286b962a9583341f73c4c, tools/loop_budget_guard.py
4d45852278c30383182eec8234a71076a81300a628fc3eaa3d29c1b912220bd6 (the first three unchanged since e9cccd28, the
guard changed in its docstring only), config/loop_spend_limits.json
1158d490737ef0f8a5e8ff84acf038889d256baf898b06adbfa769add3b40f55 (D-1164, remaining 553). No rented seal job was run
(0 USD); light_run.sealed_set_items checks the items against this request. Both local arms still run the bound
commit e9cccd28 unchanged.

## 12. D-1214 changes (written 2 Dec 2026 18:03 +0300, before FINAL, before any launch and before any reply)

Two blind Opus reviews (17:45 and 17:48) found four blocking gaps: cloud_rows_capture 206229a4 pins the old reader
b99a3b9e, so no cloud rows can be written for a first-N reading; cd_fresh_paired 1ebb9091 refuses the real contradoc
set file shape (its lines 96 to 102 read a bare list, gate_score.set_items lines 161 to 162 hold
{"contradoc": [{"item_id", "document_id"}]}); the local rows may carry no reading key (1ebb9091 line 72, line 84 for
the cloud); a late or slow chunk turned timing into "below cloud" words. D-1214 decided seven points; this section
writes them. Where it differs from sections 2 to 11, it holds; the lines it replaces are marked "superseded by D-1214"
where they stand. Nothing was launched, read or spent for it.

### 12.1 Scorer pins (point 1)

- Paired script: benchmark/baselines/cd_fresh_paired.py, commit 9be45fdec0780adc234bd676e63a5dfff09c446d, blob SHA-256
  6850889997a46358a39aca316065e483980efc26b56efe60291a72b6d8300894 (was 1ebb9091); fixture checks
  benchmark/baselines/cd_fresh_paired_checks.py b40804ccfa1618539b2f97f0335dadd52f70aeb4646b65f21d2602324a362f17: "all
  checks ran clean (45, all 5 neutralised failed, restored passed)" (neutralised: McNemar forced to 1, the
  same-documents check removed, the set file read as 1ebb9091's bare list, every file taken as carrying its reading,
  the faults mode emptied). It reads the set ids through gate_score.set_items(path, "contradoc") (gate_score.py
  74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957, unchanged since 6d37079d); --set-ids is required
  and must be the launched N's set file (cd_fresh_60_first20 51b31926 or cd_fresh_60_first40 c741126d). The method of
  section 4 is unchanged (percentile bootstrap, 2000 draws, seed 20261202, exact McNemar, the words in their order).
- Reading key: a rows file whose rows all carry a reading must carry the named one; a file whose rows carry none is
  taken as the file of --reading and the output says so ("reading_source"); a file mixing both is refused. The same
  rule holds in cd_fresh_classes.py. Role B confirms by counts only which keys rows_capture.py 54b7d954 and the
  cloud rows carry on stored np_cd rows, and whether absent documents get rows (TO_FILL 8).
- Cloud rows: a new copy, external/s05/CD_FRESH_60/score/cloud_rows_capture.py, SHA-256
  6d572295e887b6da84b7089ec237123f01c3299b9567a3af4f9d593ca540d463, fixture checks cloud_rows_capture_checks.py
  e7fb9ade485808b124eb97a4c946b434aee7a6e264cffecb8eb0743cdefbee25 beside it: "all checks ran clean (17, both
  neutralised failed, restored passed)" (neutralised: the floor path put back to 206229a4's refusal; the
  newpools_read pin put back to b99a3b9e). Pins: newpools_read.py e2b8ba29, budgeted_score.py a668d50f, beta_read.py
  eed0f5d1, gate_score.py 74d6c3d0. It takes only the readings np_cd_first20 and np_cd_first40 and only the
  judge_reason group, with fixtures on both readings. external/ is not tracked by git, so the copy is pinned by these
  hashes here. NEWPOOLS_SEMTAB_CLOUD/cloud_rows_capture.py 206229a4 is left as it is (finished reads use its pins) and
  is not used for this set.
- Per-class script (point 5): benchmark/baselines/cd_fresh_classes.py, commit
  ddd124796a362df7f2144204d3a2e9f64f3508de, blob SHA-256
  f922b12885b27419cc36e8cd6fd4ee0e89df607d08c02dfc29e74ff1fcb53eab; checks cd_fresh_classes_checks.py
  5db40209cd7fe4f825f1ab57857ff15fdc3875e1f122431ff5ff0358543a8427: "all checks ran clean (23, all 4 neutralised
  failed, restored passed)" (neutralised: every reason mapped to C, balanced accuracy forced to 1, floors forced to
  one half, tier split emptied). [This pin is superseded (18:33, before any reply) by commit
  846d2b5ae71bde40a4bbc5b7b34ace49495d3dec, blob SHA-256
  6ebf84dc6c328c9398dc6a51a1943bba25763a2effca66109809f5efc17a7bb4, checks
  c4b3e80f3c5f3d14f133a86cf247e523167132a58bd62f736cc542aea37c2dad: "all checks ran clean (26, all 5 neutralised
  failed, restored passed)", the fifth neutralisation ignoring the sub-reason. Role B's counts (TO_FILL 8) show that
  rows_capture writes a document with no run or reply in c_fallback and d_quote_fallback as reason "abstain" with
  b1_reason or shimmer_reason "missing"; such a row is now F, not A (b1_reason read first); and each arm prints its
  budgeted accuracy with the not-sure line beside it (12.6). cd_fresh_paired.py is unchanged (68508899: abstain and
  missing both count wrong there); its checks are now
  a291a51db40c24c34634585d09745dc997ab45257afa46aa81b59372bc5a1cdf, 46 checks, one more proving that rows present
  for never-run documents are set aside.]
- Launch gate (point 3): tools/loop/cd_fresh_launch_gate.py, commit fd068ceb5fae9cfbda545ea57e3731cbb705d9fd, blob
  SHA-256 7655ec042b13309020814bf0553ece93a7f1f24187673e3e7d35d25c605950fd; checks cd_fresh_launch_gate_checks.py
  38cc1f8c842a8ef6b58302ec013efeafa66df11738fd3daa9b790a6422bc66f6: "all checks ran clean (10, both neutralised
  failed, restored passed)". Read-only: mark, guard (rule (a)), intent (T0, the T0 plus 5 rule).

### 12.2 Timing (point 2)

Measured basis, seconds only, from output/light_runs/NEW_CD_FRESH60_logs2 (six chunks of 10 documents, B3 and B1,
gpu_1x_a10, commit e9cccd28): remote time less remote set-up, per document, 302.7 to 377.2 s (mean 332.9); the slowest
chunk (chunk_01: 4231.0 s remote, run stage at 459 s) gives 377.2 s, 6.29 minutes, so the earlier 6.3 is kept as the
slower honest figure. Remote set-up (weights, frozen, env) 322 to 459 s; before the remote (launch request,
activation, ssh, upload) at most 336.6 s; download at most 9.3 s; termination at most 175.1 s; a whole chunk at most
4726.4 s (78.8 minutes).

Per machine, 10 documents (N 20: two machines, cd_fresh_60_01 to _10 and _11 to _20; N 40: four, adding _21 to _30
and _31 to _40), `--types gpu_1x_a10 --arms B3,B1`:
- run window at least 1.3 x 10 x 6.29 + 7.65 (set-up) = 89.4 minutes: `--run-minutes 90`;
- item limit 20 kept (D-1195): late wait after the STOP 2 x 20 + 5 = 45 minutes;
- controller bound: start-up 12 + run 90 + late wait 45 + termination 4 = 151 minutes; results are back at most
  12 + 90 + 45 + 1 (download) = 148 minutes after the machine's launch_intent line; light_run's longest follow 152;
- hold by the D-1210 deadline rule: the guard deadline, 1.5 x 1.3 x hold - 10 minutes, must cover the longest follow
  (152): hold at least 83.1; `--hold-minutes 90` gives a deadline of 165.5 minutes, 13.5 to spare;
- per machine: guard forecast 90/60 x 1.29 x 1.3 = 2.5155 USD, cap 3.7733, controller bound 151 minutes = 3.25 USD,
  hard bound (cap less the 10-minute reserve) 3.56, expected 78.8 billed minutes = 1.69 (the slowest chunk).

Read time: T0 plus 160 minutes, T0 the time of m1's launch_intent ledger line (written by the launch gate into
t0.json). The last machine of a wave launches at about T0 plus 1 (N 20) or T0 plus 3 (N 40), at the latest T0 plus 5
(9.4's rule), so its results are back by T0 plus 153 at the bound; 160 covers it. A machine admitted after T0 plus 5
is not part of the run.

Rules for the read (cd_fresh_paired.py, from run metadata only): a chunk not back by the read time makes every
comparison "not a reading", with the figures still shown (`faults` mode, then `--faults`); documents the run window's
STOP never started are reported as never run, not F (`--never-run-local`), each comparison is over the documents run
in both arms, its n printed with the per-arm time-cut count beside it; beside each comparison a descriptive line on
the documents all three arms answered (no word, no interval). Documents with a run but no reply stay F (section 3).

### 12.3 Launch and N (point 3)

- Launch only after attempt 4's machines have ended: the launch gate refuses while any machine whose purpose starts
  with negatt4 is running.
- N by PLAN_750 rules (a) and (b) on the guard's actual reading then; rule (c) is void (attempt 4 has launched and
  ended). The thresholds, with R 6.59 and M 1.5 still unspent, storage 0.99 and no other machine running (the lead
  evaluates with what is running then):
  - N 40 (four machines): rule (a) guard spend at most 750 - 4 x 3.7733 - 4 x 0.1505 - 6.59 - 1.5 = 726.22; rule (b)
    closed spend at most 750 - 0.99 - 4 x 3.25 - 6.59 - 1.5 = 727.93;
  - N 20 (two machines): rule (a) at most 734.06; rule (b) at most 734.43;
  - both hold: N 40; only N 20's hold: N 20; neither: no run (N below 20 is not run, section 2) and the money is
    released.
  Guard reading at 18:02 (read-only, the launch gate): spend 684.01, 0 machines running. Attempt 4 at its caps
  (52.57, D-1210) would take spend to 736.58, above both thresholds; the room after attempt 4 is decided by actual
  spend, never by the caps (D-1210).
- m1 not launched (its light_run ended with no launch_intent line): no run, and a restart is allowed. A machine whose
  launch_intent is later than T0 plus 5 minutes is dropped, and N falls to the largest declared reading whose
  documents were all launched in time: 20 when m1 and m2 were (np_cd_first20), else no run; there is no reading for
  10 or 30 documents. A dropped machine's documents are not part of the run, whatever it returns.
- The cloud run starts only after N is fixed, on that N's set file, form judge_reason, cap 3.0 USD (the API
  ceiling, not the 750 Lambda limit); the exact command is in the launch steps (section 4 there).

### 12.4 Cloud single-group floor (point 4)

beta_read.cloud_arm (line 425) drops a single run group past D-241's 5 percent abstain floor, which would leave the
cloud arm with no score. Here the cloud figure is taken from judge_reason whatever that floor says: the new
cloud_rows_capture keeps judge_reason's rows as gate_score.cloud_arm gave them, passes every unanswered item as
missing (F), and writes the floor result as a gate line beside it (`<ROWS_OUT>.gate.json`: items, unanswered, the
floor, held or passed, how many unanswered the reply reader called abstain). Within the floor the reader's own
choice and reasons stand (an abstain is A).

### 12.5 Per-class figures (point 5)

cd_fresh_classes.py joins every arm's rows to role B's gold map ({item_id: {"gold", "tier"}}, role B only): outcomes
through budgeted_score.outcome_from_reason (a668d50f, refused otherwise) for the local rows and the cloud rows' own
outcome, per class C, W, A and F, recall per class ("k of n"), balanced accuracy, accuracy, the majority and minority
floors, a plain line for an arm at or below the majority floor, the tier split, and the known class counts checked
(`--expect-counts 16,4` or `34,6`). Never-run documents are left out of that arm and counted. Beside the figures,
never in their place; no outcome word changes on them.

### 12.6 Not-sure forms (point 6)

Each arm's not-sure form is stated from its pinned prompt at e9cccd28 (B3, B1's b1 form, the cloud judge_reason
form) by role B, present or absent with the option wording's SHA-256 (TO_FILL 8); cd_fresh_classes.py takes it as
--not-sure-forms and, where the arms differ, prints beside the budgeted accuracy (rule 21) that it is not like for
like.

Filled (role B, CDFRESH_PREFINAL_COUNTS, 18:17, counts and digests only):
- B3: the bundle workload's only prompt-like file, `workload/conventions/rules.md` (identical in all 60 bundles,
  SHA-256 57de3562aec11f823345194b76d46dd30fe359b4567ecd4bc11158c91489670f), holds the rule statement and no list of
  allowed answers: no not-sure option (absent).
- B1: benchmark/baselines/b1_prompt.json at e9cccd28 (LF SHA-256
  25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd), contradoc entry: the third label is the
  undecided label, offered but not invited (invite_undecided false); option SHA-256
  06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31, 9 characters.
- cloud: the judge_reason prompts of cd_fresh_60_first20 (9075d316) and cd_fresh_60_first40 (e00538bb) carry the b1
  form's option set (b1_prompt sha ab607fd5 in both files), the same option, 06be3f2d, offered not invited, one option
  digest across all 20 and all 40 prompts.
- So the forms differ: B1 and the cloud offer the same not-sure option, B3 offers none. Role B passes
  `--not-sure-forms` as {"B3": {"present": false}, "B1": {"present": true, "option_sha256": "06be3f2d..."},
  "cloud": {"present": true, "option_sha256": "06be3f2d..."}} (in full), and beside every arm's budgeted accuracy
  (rule 21) the line reads that the forms differ and the budgeted accuracy is not like for like. (d) composes B3 with
  B1, so its abstentions can come only from B1's offered option or from no answer.

### 12.7 Text (point 7)

- Class counts are known (role B, D-1211): first 20, 16 positive and 4 negative; first 40, 34 and 6. Majority floors
  0.80 (N 20) and 0.85 (N 40), minority floors 0.20 and 0.15.
- Fixed sentence beside every comparison: "At this N a shown difference means one arm is no better than always
  answering the majority label; "no difference shown" does not mean equal." (At N 20 a word needs at least 30 points,
  so the lower arm is at most 0.70, under the 0.80 floor; at N 40 at least 15 points, so at most 0.85, the floor.)
- The three comparisons are one family, each read at 0.05, uncorrected for the three, and the report says so.
- "Not a reading" faults are listed mechanically from run metadata (cd_fresh_paired.py faults mode), never by hand.
- The tier make-up of the first N is role B's, counts only (TO_FILL 8), printed beside every figure with the tier
  split. Filled (role B, 18:17; positive = contradictory): first20, tier 0 none, tier 1 14 positive and 2 negative,
  tier 2 2 and 2 (16 and 4 in all); first40, tier 0 none, tier 1 30 and 2, tier 2 4 and 4 (34 and 6). All 60: tier 1
  48 and 2, tier 2 5 and 5. So most negatives sit in tier 2 (2 of 4 at N 20, 4 of 6 at N 40), and the tier split
  and the negative recall rest on the same few documents; the report says so beside them.
- Superseded text is marked where it stands, not deleted.
- The start files check that DECISIONS holds the line "CONTRADOC_FRESH_PREREG FINAL sha256 <hex>" with this file's
  SHA-256 at the launch, and that the status line no longer says DRAFT.

### 12.8 Money after attempt 4

| N | Machines | Guard forecast | Caps | Controller bound | Hard bound | Expected | Cloud (API) |
|---|---|---|---|---|---|---|---|
| 20 | 2 | 5.03 | 7.55 | 6.49 | 7.12 | 3.39 | 20 calls, cap 3.0, expected about 0.36 |
| 40 | 4 | 10.06 | 15.09 | 12.99 | 14.23 | 6.78 | 40 calls, cap 3.0, expected about 0.73 |

Each launch is under the 50 USD step pre-approval (D-1127). Seal: 0 USD (D-1206). If the cloud path makes 2 calls a
document, as on fresh60, the expected cloud figures double (0.73 and 1.45) under the same 3.0 cap. The TO_FILL 6 sums
of 17:10 (704.95, 727.29, 741.35) are stale: they assumed two machines at cap 6.29 and attempt 4 not launched.

## 13. FINAL (2 Dec 2026 18:34 +0300)

This file is FINAL from this line: no TO_FILL remains, both blind reviews are answered (D-1214, D-1220, item 7), and
no launch, reply or figure exists. Any later change is a dated addition that names its reason; the start files
refuse unless DECISIONS holds "CONTRADOC_FRESH_PREREG FINAL sha256" with this file's SHA-256.
