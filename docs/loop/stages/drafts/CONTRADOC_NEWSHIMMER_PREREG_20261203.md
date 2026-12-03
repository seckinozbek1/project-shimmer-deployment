# ContraDoc on never-read documents with the new Shimmer (D-1277 fixes): pre-registration (DRAFT, 3 December 2026)

Status: DRAFT. Written 2026-12-03 03:11 +0300 by a lead helper under D-1273 (Seckin 01:34, G-20261203-0135: a
new-document ContraDoc paid run with the fixed Shimmer, inside 750, N reduced if needed), D-1277, D-1279, D-1280 and
Opus check 2 of the D-1277 fixes (03:00, its blocking items (1), (2), (3) and (9)). Modelled on
docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md (FINAL, SHA-256 79e25a12, "the model prereg" below); its structure
and wording are kept where they still apply. Nothing launched, staged, drawn, spent or read for this text; no
benchmark key, run output, reply text, input or role folder was opened. It becomes FINAL when every TO_FILL (list at
the end) is filled, two blind Opus reviews are answered, and the line "CONTRADOC_NEWSHIMMER_PREREG FINAL sha256
<hex of this file>" with its commit is in DECISIONS, before the first launch and before any reply exists.

Filled 3 Dec 2026 (lead helper, after D-1282, before any staging, launch or reply): TO_FILL 1, 2 and 5, most of 7
and the runner part of 4, from `git show 35ecbe91:<path> | sha256sum` (LF bytes of the commit, never a working copy) and the
records named beside each value. No benchmark key, run output, reply, input or role folder was opened.

Revised 2026-12-03 05:06 +0300 (lead helper) after round 1 of the blind reviews (both FINAL-NO, DECISIONS note
05:01), applying the lead's decisions: never-run documents are F at N 14; scorer commit afe646b6; G2 row removed
(D-1284); exact launch, pin, scoring and cloud command lines; failure outcomes under D-1088. Read for it: role B's
CDFRESH_N41_STAGE hand-back JSON and MD files (counts and digests) and the staged folder names only.

### Still open

- TO_FILL 6: API credit left at launch, the causal cloud read's actual spend, the cloud plan's worst case, the
  deprecation reading date, the pricing page's date read, and the FOR_SECKIN.md heading text for this run (with its
  line "Onay: kural 4, D-1164 (<time>)") passed to `--seckin-approved` (section 6), the API spend since the
  D-1164 reading (section 7), and the cloud prompts file used (role B's `b1_prompts.json` 0d92661c or the lead's
  gate-prompts rebuild, with its SHA-256).
- TO_FILL 9: the two blind Opus reviews (round 3) and their answers, then FINAL.

Revised again 2026-12-03 (lead helper) after round 2 (both reviews of ddf31b0a FINAL-NO), applying the lead's
decisions E1 to E10: BA headline (rule 21), cloud cap and a retry line inside the 750 plan (rule 4), the rule 4
approval heading, the missing-arm arithmetic, retry selection, bound_declaration in the dry check, launch failures,
exact scoring scripts, the cross-version sentence, and the name of the removed 1.50 row.

Heading for every table of this run (rule 2): "ContraDoc is a side measure, a no-harm check: Shimmer keeps the bare
model's ability here (roughly equal is the expected and acceptable result); no main claim rests on it."

## 1. The question, and what the pool allows

On ContraDoc documents that no arm has run or read, how do quote-checked Shimmer at the new commit (the D-1277 fixes),
the bare model (B1) and the cloud reference compare in budgeted accuracy (rule 21, the headline), with binary accuracy
per document at full coverage beside it (rule 20)? Same documents, same scoring,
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
(m1 _41 to _47, m2 _48 to _54).** N is never grown after a launch and never shrunk: a document of the 14 that never
started, or started and gave no reply by the read time, counts F in that arm at N 14 (rules 20 and 21: F includes
"no reply because the run never happened"), with the reason in a line beside the figure. Documents _55 to _60 are not
run and stay unread.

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

The class counts of the first 14, counted by role B before the launch (TO_FILL 3, filled): 13 positive and 1
negative (tier 1: 12 and 0; tier 2: 1 and 1). The majority floor is 0.9286, the minority floor 0.0714, and the
negative class is one document: its figure is that document's outcome, never a rate. This is said beside every
figure (section 5).

Staging (STAGE-A, light path, rule 18): the CD_FRESH_60 seal at e9cccd28 cannot carry the fixes and is not used. Role
B stages cd_fresh_60_41 to _54 fresh at the merge commit (one keyless bundle a document, tools/stage_workload.py, B1
items, the cloud held layout and a set file of exactly these 14 in gate_score.set_items' contradoc shape, set name
cd_fresh_60_n41_14; done, TO_FILL 4 filled: staged_digests c85d60ed, passes 3ba37325). A development-path run, unsealed,
from a bound commit; no sealed claim is made.

## 3. Version, commit and declared values (all before any reply; Opus check 2 item (9))

- Version label (D-1243): "new Shimmer 35ecbe91" for the pipeline arm and for (d); B1 "bare model at 35ecbe91"; the
  cloud by its model id, read live. The merge commit is the D-1277 merge into the lead branch after both Opus checks
  (D-1282, 3 Dec 03:55): commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1, tree
  675214f47bed30eaea8a673b513b2bf21e244320, parents 9d134eb9 (lead) and 65e9a907 (builder/d1277-contradoc-fixes,
  "D-1277 review fixes: split stamp and refusal, no-space cut count, coverage vs relations, check 844", after
  8ecf0b7f). Below, "the merge commit" is 35ecbe91.
- config/semantic_thresholds.json SHA-256 at 35ecbe91:
  b89fcfac6eea55130db82a3833927fbc4446bdf9a3f29ae45c7833a428859f06 (was 11643fb7 at the model prereg's commit
  ad02d099; changed by bfb6a6f0: choice_decision.passage_pair 0.95 and its _passage_pair_note). config/passage_pairs.json
  SHA-256 at 35ecbe91: cb65ab7d6e16a47087366fb8035915177b7f4e0fccb833e85c3b27bedf50d9ab (was cfd650d7; changed by
  bfb6a6f0 and 8ecf0b7f: the `coverage` and `sentence_end` blocks and the form_note).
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
  values at 35ecbe91 (filled from the files and scripts/passage_pairs.py 0788ca3ad6ce519cbd6dd059779c610fe82fcb27c06dd4d3ef773b13be23e11b):
  - fix (1): config/semantic_thresholds.json `choice_decision.passage_pair` 0.95, with `_passage_pair_note`
    (source_decision D-918, development_set DEV_contradoc_decision D1 and D2, measured_on "the passages as split
    before D-1277's fixes (2) and (3)").
  - fix (2): config/passage_pairs.json `sentence_end.no_space_min_letters` 3, read by
    passage_pairs.no_space_min_letters into sentence_split.no_space_ends (scripts/sentence_split.py
    183913de101e11554b64c386cb775914a0938571a3c4a194271640e4a739aac8).
  - fix (3): config/passage_pairs.json `coverage` {neighbours 1, adjacent true, pairs_per_passage 2, limit_cap 60},
    read by passage_pairs.coverage_of and limit_for; a document of n passages gets min(60, max(40, ceil(2 n))) pairs;
    `limit` stays 40 (check 324). Coverage together with relations mode is refused (COVERAGE_WITH_RELATIONS); the
    ontology runtime ships off.
  - fix (6): no config key; code in scripts/agent_wrapper.py (f1e7e4abe75654bb8c060615ea845c7c038fb962e30f2d439219a7f10d2bb345,
    the D-1277 fix (6) block in run_task).
  - Saved row fields (the pair step's calls record, passage_pairs.py at 35ecbe91): `coverage` {passages, limit, pairs,
    neighbour_pairs, adjacent_pairs, ranked_pairs, passages_in_no_pair}, present only with a declared coverage;
    `split` {rule, no_space_min_letters, no_space_cuts}, present under any split other than the old one, with rule
    "sentence_split.ends+no_space_ends.v2" and no_space_min_letters 3 at this commit (the old split is "sentence_split.ends",
    no letters, and a record with no `split` is read as that). `split.no_space_cuts` is the per-document count of
    passages that end at a cut only the no-space rule found.
- Disclosure, fixed beside every figure: "Fixes (2), (3) and (6) and their values were chosen after reading the errors
  on the 20 near-copy documents (cd_fresh_60_01 to _20), so those 20 are design data; they are not in this run and no
  figure here is compared with them."
- JUDGE pair records are now typed: with a passage_pair value a pair whose both orders are FLAG becomes a record
  (relation contradiction, record_verdict irregular, quote and quote_b, text_screened true, source_rule_id), which
  records.is_typed_record accepts and mapping.classify reads as FLAG, and which the quote-checked reader (quote_read,
  typed records with quotes) now sees. On the near-copy 20 no such record existed (D-1246). The quote_read pin is the
  one config/shimmer_system.json (dc83e722791db18e6ba503ff39782832a525e603a9297986477a20e3edd81a50, unchanged since
  ad02d099) names at 35ecbe91: rule_source benchmark/baselines/quote_read.py, rule_source_sha256
  dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc, and the file's own bytes at 35ecbe91 hash to it.
  The D-1272 side-source branch is not merged; the side source stays off here.
- Split stamp (D-1282): the split that made a document's passages is saved with the pair step and in the pair prompts
  files (field `split`, above). The re-readers pair_judge, choice_read, fresh_test and judge_calibration refuse a
  record of another split or an unknown rule (passage_pairs.record_passages, SPLIT_REFUSED); an unstamped record is
  read only when both splits cut its text alike. No record, prompts file or run made before 35ecbe91 is read for this
  run (D-1282 check 1 item 1: none was made at the unstamped commits bfb6a6f0, a639d311, 8ecf0b7f); every re-reader
  runs at 35ecbe91. Blobs at 35ecbe91: benchmark/baselines/pair_judge.py
  5f5511e32fc012e0a9dd1d54b839def08c0049318d00b60afbe39ee033775974, choice_read.py
  a5fb66dafbd9db97aa50a20c3265e97eb864668662d242b625c3885f4f173453, fresh_test.py
  c0c366e1d124ccca0eab7623486e35d9942d423bfac6cd596b330e282f1ef742, judge_calibration.py
  f14993d4a3e55b2006c84d7419afef0c057e9d5d4951865f4ba47678e0dbc97f (all four changed since ad02d099 by D-1277 for
  the refusal). tools/contradoc_leaning.py, which the D-920 coverage reader uses (section 5), carries no split check
  (D-1282 does not list it among the refusing readers; its change since ad02d099 is docstring only); for it the rule
  "no record from before 35ecbe91 is read" is what holds.
- Not in this run: fix (4), a second-family judge, and fix (5), a whole-unit plan (D-1277). The run measures fixes (1),
  (2), (3) and (6) together; no part is attributed to one fix.

## 4. Arms and composition (D-1150, rule 22)

| Arm | What |
|---|---|
| (d) quote-checked Shimmer, the headline | B3 at the merge commit composed with B1 on the same documents by quote_read.build_quote_arm through fallback_read_v2, as shimmer_system declares |
| B1, bare model | B1 at 35ecbe91, the pinned B1 prompt (benchmark/baselines/b1_prompt.json at 35ecbe91, SHA-256 1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee, unchanged since ad02d099; it differs from e9cccd28's 25a7d40e only by the added pubhealth, pubhealth_four, cladder and corr2cause entries and the note naming them; the contradoc entry is identical), same documents, same machines |
| cloud reference | judge_reason, as the model prereg (same model alias read live, same scoring); declared set cd_fresh_60_n41_14 of config/cloud_reference_sets.json at afe646b6, blob SHA-256 bcd678f2bd167b9bd39b58b2dea4a795e9fc39f4e791953174352681eb794bdd (D-1283) |
| pipeline alone | B3 without composition, shown beside, never the headline |

The cloud arm fits: 14 calls, cap 3.0 USD, expected about 0.30 (first20: 0.4313 for 20 calls). Its cap is counted in
the 750 plan of section 7 (rule 4: rented-machine and API spend count together under 750); it must also fit the API
credit (credit left 60.99 at 20:46 on 2 Dec, less 0.43 for the first20 cloud run and the causal cloud read's actual
spend, TO_FILL 6).

No plain Shimmer run (rule 22). Fixed sentence beside the (d) figure: "Selected on these test sets, after their
results were seen; it is at the bare model's level, not shown above it, and part of its answers are the bare model's."
Beside it the kept and taken counts as quote_read prints them.

Retry rule (rule 21 point 4), the same for every arm: no document is retried on its own. A document with a run but no
reply, and a document that never started (the run window's STOP, a machine ended early, a cloud prompt not sent),
counts F in that arm at N 14, with its reason in a line beside the figure (D1 of the 05:01 revision; rules 20 and
21). At most one machine retry in all for the run (the first failed part; a second failed part gets none, its
items F). One identical part retry rule for every arm, by D-1088's procedure only (one Fable fix, one retry), only for a failed
part (section 6, "Failure outcomes") and only before any reply of that part is read. D-1088's 80 USD is an API
generator total, not a machine cap; the money bound of a retry is section 7's retry line (one machine, cap 3.7733;
for the cloud, the rest of its 3.0 cap) under the 750 limit and the 50 USD step pre-approval
(config/loop_spend_limits.json). Selection after a retry: the retry's run replaces the failed run only for the items
that have no reply in the first run; an item answered in the first run keeps its first reply. A part that fails again
keeps its unfinished documents F.

## 5. The bar and the outcome words, written before any number

Headline measure, every arm (rule 21): budgeted accuracy BA = C / (N - min(A, 0.05 N)) at N 14 (the free budget is
0.7 of a document), by budgeted_score.py (below). Beside it, never in its place (rule 20): binary accuracy per
document at full coverage (an abstention, empty, refused or unreadable answer counts wrong), cluster = document (one
per source group). The paired comparisons below are made per document on C against not C (the full-coverage
correctness), which is what cd_fresh_paired.py computes; the report says so beside each word.

Three paired comparisons, each a paired percentile bootstrap over the documents (2000 draws, seed 20261202, the
constant SEED of cd_fresh_paired.py, which takes no seed flag; 95 percent) and an exact two-sided McNemar on the discordant documents, by benchmark/baselines/cd_fresh_paired.py
(blob SHA-256 at 35ecbe91 6850889997a46358a39aca316065e483980efc26b56efe60291a72b6d8300894, unchanged since the model
prereg's FINAL; checks cd_fresh_paired_checks.py a291a51d, 46 checks): (d) against B1, (d) against cloud, B1
against cloud. One family, each read at 0.05, uncorrected for the three, and the report says so.

Outcome words, one per comparison, checked in this order:
1. "not a reading": role B's read STOPs (one re-placement allowed for a mechanical fault, before any figure, under
   D-1088: one Fable fix, one re-placement), or a machine ran on a type other than gpu_1x_a10, or a run's commit or
   plan commit is not the merge commit, or a machine is not back by the read time (faults listed mechanically from
   run metadata by role B's step S3, section 8.1, passed to cd_fresh_paired.py as `--not-a-reading`; figures still
   shown). cd_fresh_paired.py's own faults mode is not used: it checks against its constant BOUND_COMMIT e9cccd28 and
   reads a sealed-set session folder, which this staged run does not write.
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

Beside every figure, never in its place (rule 20): a gate line with coverage, F counts and, among them, the
never-started and no-reply counts with their reason ("counted F at N 14: never started" or "... no reply by the read
time"), cap kills, late items, the tier split, the class counts and floors of the 14 (13 positive, 1 negative;
majority floor 0.9286, minority floor 0.0714), per-class recall with its count ("k of n"), balanced accuracy, the
majority and minority floors, a plain line for an arm at or below the majority floor (cd_fresh_classes.py,
6ebf84dc6c328c9398dc6a51a1943bba25763a2effca66109809f5efc17a7bb4 at 35ecbe91 and afe646b6, unchanged; checks
c4b3e80f, 26 checks; `--expect-counts 13,1`), the version label, the gate line (section 8), and these three fixed
sentences:
- "The not-sure forms differ: B1 and the cloud offer the same option (06be3f2d), B3 offers none, so abstention and
  budgeted accuracy are not like for like between B3 (and (d)) and the other arms."
- "The negative class is one document: its figure is that document's outcome, never a rate."
- "No figure here is compared with a figure of another Shimmer version (plain Shimmer e9cccd28 or quote-checked
  Shimmer at an earlier commit), in a table, a sentence or a difference (D-1243, D-1281)."

No-space cut count (Opus check 2 item (2)): for every document the number of sentence ends made by fix (2) (the
per-document count on the saved row, `split.no_space_cuts` of the pair step's record), reported by gold class (sum, median, documents with at least one),
beside the figures. On the near-copy 20 such stops sat more often in positives (11 of 16 against 1 of 4, D-1272), so
the split is stated as a possible trace of how the files were made; it is never a signal and no figure is adjusted
by it.

Coverage rule (Opus check 2 item (3)): D-920's, as role B's scorer applies it: a document is answered when its run
holds saved pair decisions (pairs asked in both orders); contradictory with a kept pair at 0.95, else judged none; not
answered only when no pair decision was saved. tools/coverage_check.py's own pair rule (with `--runs`, every pair
CLEAR in both orders) is not used. Scorer: role B's BSCORE scorer of the untouched ContraDoc set (D-920, D-921,
D-930), external/s05/R2_ROLE_STARTS/BSCORE/score_untouched.py SHA-256
159553d98685412e68cd833b93b19164beda0671de692408ea2a300aca2b18ab, function coverage() (D-920 comment: a silent row
whose run holds a kept pair at the threshold reads post_hoc_threshold, one with saved pair decisions and none kept
judged_absence), with bscore_common.py 8db8f31c6ee421b635feb47096e49f7dbb0e83ce015b07cbc9a6f7dd473579f7,
judged_state() (contradictory with a kept pair, both orders FLAG; judged_none when a pair was asked in both orders
and none is kept; not answered when no pairing map, no pair asked in both orders or no saved decisions). It then
counts through coverage_check.main with no `--runs`, so only the counting and the 5 percent limit of
tools/coverage_check.py (c3139a6eeaa8639adec213483d425f5c9cc814314b811f453b5f375cb30230df at 35ecbe91 and afe646b6;
since ad02d099 a docstring change only, 65e9a907) are used. bscore_common imports the product modules from one frozen
code tree: `load_code(code)` takes the tree given, else the environment variable BSCORE_CODE, else BUNT dab39cc4.
For this run the tree is given explicitly, `load_code(<SCORE_WT>)`, the worktree of the afe646b6 scorer bundle
(section 8.1, step S5), so BSCORE_CODE is not read and need not be set (role B's Bash refuses environment prefixes;
if a start file ever sets it, it is `set BSCORE_CODE=<SCORE_WT>`). The whole-set entry score_untouched.main is not
run (its sets are scitab and contradoc of the untouched delivery, and its record writes the constant code_commit
dab39cc4); only its coverage() is called. At afe646b6 the product files equal 35ecbe91's:
tools/contradoc_leaning.py is 4718178464ea70f2affb7f7d80f88dcdd5ffb30dd7108d9b9e2af0e55bb1e6b0 (docstring change only
since ad02d099, a639d311) and scripts/choice_decision.py a925e45b5feb34657345e499499fb21835502de5897174da0d24e7830eb776f0
(changed by bfb6a6f0, D-1277). The threshold passed is 0.95, the value the run itself settles at, so the post hoc
reading and the run's own reading agree (contradoc_leaning docstring at 35ecbe91). These files live outside git
(external/), so they are pinned by these hashes here. Under rule 20 the coverage result is a gate line; BA and the
full-coverage accuracy are computed whatever it says.

Rule 21, the headline: budgeted accuracy BA = C/(N - min(A, 0.05N)) per arm through benchmark/baselines/budgeted_score.py
(a668d50f), seed 20261203, with full-coverage accuracy (rule 20), coverage, selective accuracy, escalation rate, strict accuracy, effective reliability
and F rate beside it; not-sure forms per arm stated from the pinned prompts at 35ecbe91: B1, the contradoc entry
of b1_prompt.json 1ae97a76 (identical to e9cccd28's), undecided label "undecided", option SHA-256
06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31, invite_undecided false (offered, not invited);
the cloud, confirmed by role B on the 14 new judge_reason prompts (CDFRESH_N41_STAGE 40d42328), the same option
06be3f2d, 9 characters, offered not invited, one option set across the 14; B3, confirmed on the 14 new bundles
(workload/conventions/rules.md, one digest 57de3562 across the 14), none: the one rule CONV-CDOC-01 carries no answer
option. So B3 and B1 (and the cloud) are not like for like on abstention, said beside every figure (the fixed
sentence of the beside-every-figure list above); excess abstentions go to the escalation queue
(ESCALATION_QUEUE.md) as one blind batch.

Alpha line (rule 19) beside every figure: ContraDoc 0.875, 7 of 8 items, Wilson 95 percent [0.529, 0.978], plain
Shimmer, alpha, other documents. It is the bar line only: no difference is computed or worded against it (D-1243).
Conflict noted for the lead: rule 19 asks for the line, D-1243 forbids cross-version comparison; resolved here by
showing it as a bar, not a comparison.

No comparison with the near-copy 20 (D-1231, D-1246, the 02:59 side re-score) or with any figure of another
version (D-1243): not in a table, a sentence or a difference.

One look: the words are fixed once at the read time on all N documents; anything finishing later is on a separate
line "after the read time, not part of the outcome" (rule 13).

## 6. Machines, chunks, time and read time (light path, A10 only, 1.29 USD an hour)

- Runner tools/loop/light_run.py run at the lead tip (blob SHA-256 in the forecast line; at 35ecbe91
  a7c40f854a6283cc8a8405a7b80404c21d756efdcc0e76c221749e58ec55c838, changed since the model prereg's launch blob
  fd87235d by 8602a7a1, replay prompts read by the bound commit's own reader, and 76d4eec3, the bound reader's child
  run with Python -I -B and a minimal environment; neither touches the ContraDoc path; same blob at afe646b6), one
  call a machine, run from the main checkout at the lead tip (the code it ships is the `--commit` tree, never the
  checkout's); tools/loop/light_remote.py 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 at
  35ecbe91 (unchanged).
- Items: the staged folder (role B's hand-back) holds exactly 14 folders, named by bundle, `cd_fresh_60_41` to
  `cd_fresh_60_54` (listed by name 3 Dec; these are the item ids light_run.item_list reads as
  `<staged>/<id>/workload` and `<staged>/<id>/b1/`). m1 takes the first 7 in sorted name order, m2 the next 7.
- Pin (`--pin`): the light path's existing pin file external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json, used by every light
  run since CD_FRESH (CD_FRESH, AL1, ND36 and causal B1 launch steps). `light_run.py pin` (its arguments:
  `--b3-manifest M --b1-manifest M --install-lock F --project-store J --out PIN`) is not run again: DECISIONS holds no
  `light_run.py pin` line naming the manifests and project store it was built from, and the file is what earlier runs
  launched with. Before the launch the lead checks, from the main checkout:
  `py -3.12 -X utf8 -c "import hashlib,sys; [print(hashlib.sha256(open(p,'rb').read()).hexdigest(), p) for p in sys.argv[1:]]" external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json external/s05/LIGHT_RUN/install.lock`
  which must print 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3 and
  2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38. A pin that differs from 56eedc87 (or a lock that
  differs from 2e585327): stop, no launch, a FOR_SECKIN line.
- Dry check (unpaid, laptop, before any launch; as the causal B1 launch steps' section 5):
  `py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=['tools/loop','tools','scripts']; import light_run as l; c=sys.argv[1]; f,t=l.code_package(c); p=json.load(open('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json','rb')); print(len(f),'files; decoding',l.decoding_refusal(f,p)); print(l.system_decision('B3,B1',c,None,None)); b=l.bound_declaration(f); dec=b.__enter__(); rows,payload=l.item_list(sys.argv[2],sys.argv[3].split(','),json.load(open(sys.argv[4])),['B3','B1'],dec); b.__exit__(None,None,None); print(len(rows),'items')" 35ecbe911bae93f576e1f5553f4d3343c1e661e1 <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged cd_fresh_60_41,cd_fresh_60_42,cd_fresh_60_43,cd_fresh_60_44,cd_fresh_60_45,cd_fresh_60_46,cd_fresh_60_47,cd_fresh_60_48,cd_fresh_60_49,cd_fresh_60_50,cd_fresh_60_51,cd_fresh_60_52,cd_fresh_60_53,cd_fresh_60_54 <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\passes_cd_n41_14.json`
  must print `decoding None`, a quote_checked decision with arms B3 and B1, and `14 items`; anything else: no launch.
  The `declare` passed is the bound commit's own reader, `light_run.bound_declaration(code_files)` (a context
  manager; the real run uses `with bound_declaration(code_files) as declare:`, light_run.py lines 869 and 875 at
  afe646b6), entered and left explicitly here because a `-c` line cannot hold a `with` block.
- The two launch commands (paid; each in the background with its own log; from the main checkout, `cd /d` to it
  first; `if not exist output\light_runs\CD_N41_logs mkdir output\light_runs\CD_N41_logs`):

  m1:
  `py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 --pin external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock external\s05\LIGHT_RUN\install.lock --staged <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged --items cd_fresh_60_41,cd_fresh_60_42,cd_fresh_60_43,cd_fresh_60_44,cd_fresh_60_45,cd_fresh_60_46,cd_fresh_60_47 --b1-passes <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\passes_cd_n41_14.json --arms B3,B1 --purpose cd-n41-m1 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 100 --item-minutes 20 --out output\light_runs\CD_N41 > output\light_runs\CD_N41_logs\m1.log 2>&1`

  m2, 60 s after m1's `launch_intent` ledger line:
  `py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 --pin external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock external\s05\LIGHT_RUN\install.lock --staged <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged --items cd_fresh_60_48,cd_fresh_60_49,cd_fresh_60_50,cd_fresh_60_51,cd_fresh_60_52,cd_fresh_60_53,cd_fresh_60_54 --b1-passes <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\passes_cd_n41_14.json --arms B3,B1 --purpose cd-n41-m2 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 100 --item-minutes 20 --out output\light_runs\CD_N41 > output\light_runs\CD_N41_logs\m2.log 2>&1`

  Hashes beside the commands: staged_digests.json c85d60ed (70 files, 0 differing), passes_cd_n41_14.json 3ba37325,
  install.lock 2e585327, pin 56eedc87. Recorded at launch: T0 (clock), machine names, `forecast_usd`, `cap_usd`,
  `deadline_epoch` from `%LOCALAPPDATA%\shimmer_light\<name>\state.json`, the guard reading.
- At most 2 machines for this run (rule 27; D-1232 at most 4 loop machines in all; the addendum: the ContraDoc run
  launches only while 2 or fewer machines run). A guard reading (spend, running machines, running caps) is written
  before each launch.
- Per machine: guard forecast 90/60 x 1.29 x 1.3 = 2.5155 USD, cap 3.7733; deadline 165.5 minutes; longest follow 12 +
  100 + 45 + 4 = 161; results back at most 12 + 100 + 45 + 1 = 158 minutes after its launch_intent.
- T0 = m1's launch_intent ledger time. N is 14 whatever the machines do (section 2): a document not run or not back
  is F, never dropped.
- Read time: T0 + 170 minutes, or, when m2's launch_intent is later than T0 + 5 minutes, m2's launch_intent + 165
  minutes (the later of the two); written into DECISIONS at m2's launch, before any reply. At the read time the lead
  copies, as they stand, of each run folder `output\light_runs\CD_N41\<run id>\` (the two first runs and any retry
  run) only `light_run_summary.json`, `plan.json` and `results\` (a staged run writes no session folder), and the
  cloud run folder or folders (`..._judge_reason` and any `..._judge_reason_r2`), to role B, which scores once
  (section 8.1). A machine not back is copied as it stands or not at all; that never stops the read.
- Failure outcomes, written before any launch:
  - Guard refusal at launch (machine count or spend), or a guard reading whose `cap_usd` for the launch would be
    below 3.7733: no launch; wait for the next guard reading; launch the same command once the guard admits it with
    the full cap. T0 (for m1) or m2's launch time moves to the new launch_intent and is written into DECISIONS with
    the reason; the read time follows the rule above.
  - A failed part: the reaper or the watchdog ends a machine before its items finish (activation beyond the assumed
    12 minutes; item minutes 20 and hold 90 were sized with the reaper margin, deadline 165.5 against a longest follow
    of 161), activation timeout, SSH not ready, the remote run not starting, or the pinned image no longer offered.
    Procedure by D-1088 (one Fable fix, one retry; D-1088's 80 USD is an API generator total, not a machine cap): at
    most ONE machine retry in all for the run, given to whichever part fails first; a second failed part gets no
    retry and its unfinished items are F at N 14. The one retry runs that machine's command with `--purpose cd-n41-m1-r2` (or `-m2-r2`) and the log `m1_r2.log` (or
    `m2_r2.log`), everything else unchanged, money bound by section 7's retry line (one machine, cap 3.7733), launched
    before the read time. Selection: the retry's run folder (a new run id under `output\light_runs\CD_N41`) is used
    only for the items with no reply in the first run; an item answered in the first run keeps its first reply. A
    failure of the retried part, a second failed part, or items still unfinished at the read time: those documents are F in both local arms at N 14
    (section 2, section 8.1 rule for a missing arm or document). A retry's replies are read only if back by the
    read time (rule 13: later is a separate line).
  - A machine on a type other than gpu_1x_a10, or a commit other than 35ecbe91: "not a reading" (section 5), figures
    still shown.
- The cloud arm (section 4), once, after m1's launch_intent (N is 14 from the start, so no N file is needed), from
  the main checkout at the lead tip afe646b6 (benchmark/baselines/cloud_reference.py
  018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41, config/cloud_reference_sets.json bcd678f2), with
  `<H>` = `<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/CDFRESH_N41_STAGE/cloud/cd_fresh_60_n41_14`
  (set file `<H>/set_ids.json` 3d04511a, prompts file `<H>/b1_prompts.json` 0d92661c, held build `<H>/held`):

  `py -3.12 -X utf8 benchmark/baselines/cloud_reference.py plan --gate-set <H>/set_ids.json --gate-set-name cd_fresh_60_n41_14 --gate-held <H>/held --prompts <H>/b1_prompts.json --group judge_reason`

  `py -3.12 -X utf8 benchmark/baselines/cloud_reference.py run --gate-set <H>/set_ids.json --gate-set-name cd_fresh_60_n41_14 --gate-held <H>/held --prompts <H>/b1_prompts.json --group judge_reason --cap-usd 3.0 --credit-usd <credit left, TO_FILL 6> --price-input-per-mtok 5.0 --price-output-per-mtok 25.0 --price-source "https://platform.claude.com/docs/en/about-claude/pricing, <date read>" --deprecation-checked "https://platform.claude.com/docs/en/about-claude/model-deprecations, <date read, TO_FILL 6>, not deprecated" --seckin-approved "<HEADING>" --out output/cloud_reference/cd_n41_14_judge_reason`

  Approval (rule 4: rented-machine and API spend up to 750 is approved, G-1600, G-1605, D-1164; the form
  cloud_reference.py's check_approval reads at afe646b6, lines 987 to 1009): at launch the lead appends to
  FOR_SECKIN.md (the file beside the API spend store, `Path(store).parent / "FOR_SECKIN.md"`) one heading for this
  run and, under it, before any next heading, exactly one line:

  `## <launch time from Get-Date, e.g. 2026-12-03 HH:MM +0300> ContraDoc n41 cloud arm (judge_reason, 14 calls, cap 3.0 USD)`
  `Onay: kural 4, D-1164 (<the same time>)`

  `<HEADING>` is that heading's time and title as written (any text that occurs in exactly one heading line of the
  file; check_approval needs exactly one heading naming it and exactly one line matching
  `Onay: kural 4, D-[0-9]+ \(<time>\)` under it). The heading text and the pricing page's date read are TO_FILL 6.
  One heading approves one run; the retry (a resume of it) may name the same heading (approval_unused, `chain`).

  The plan runs first with no call; the prices are re-read from the pricing page at launch (5.0 and 25.0 USD a
  million tokens on 9 Nov). If the lead tip's cloud_reference.py refuses role B's prompts file, the lead rebuilds it
  with `cloud_reference.py gate-prompts --held <H>/held --out output/cloud_reference/cd_n41_prompts/n41_lead_tip.json`
  and uses it only when its prompt digest equals TOKEN_COUNTS_N41_14.json's `prompt_digest_cloud` 889c144a (as
  D-1182). Its replies are read at the same read time. Outcomes:
  - An API error stops the run: the part is failed; D-1088's procedure: one Fable fix, one retry with the same
    command plus `--resume-from output/cloud_reference/cd_n41_14_judge_reason --resend-no-answer`, `--out
    output/cloud_reference/cd_n41_14_judge_reason_r2` and `--cap-usd` = 3.0 less the first run's `spent_usd`.
    `--resend-no-answer` (cloud_reference.py at afe646b6) sends again the prompts the first run recorded as
    no_answer; only answered prompts carry forward, never resent. Selection: the _r2 folder is used only for the prompts with no answer in the first
    run; a prompt answered in the first run keeps its first answer. Prompts still unanswered after it are F at N 14.
  - The 3.0 USD cap reached: the run stops; counts (sent, answered, unsent) reported; unsent prompts are F.
  - The model alias reads as deprecated or retired (the live read or the deprecations page): STOP the cloud run (the
    CLAUDE.md hard rule: a deprecated model stops the run); never substitute another model; the 14 documents are F
    in the cloud arm with that reason beside the figure (section 8.1, rule for a missing arm).

## 7. Cost basis, forecast and cap

| Step | What | Realistic worst USD | Cap USD |
|---|---|---|---|
| 0 | role B staging, set file, cloud prompts (done, unpaid) | 0 | 0 |
| 2 | B3 and B1 on N 14, two A10 | 3.55 | 7.55 (2 x 3.7733) |
| 3 | cloud reference, 14 calls (API; counted under 750 by rule 4), a retry inside the same cap | 0.30 expected, plan worst TO_FILL 6 | 3.0 |
| 4 | retry line: at most one machine retry in all for the run, the first failed part (section 6) | 1.78 | 3.7733 |
| Run total (Lambda and API, under 750) | | 5.63 (3.55 + 0.30 + 1.78) | 14.32 (7.5466 + 3.0 + 3.7733 = 14.3199) |

Row 1 is removed by D-1284. The addendum (5cb6433b) and D-1280 called it "staging and re-seal" machine time (1.50);
this prereg's table called it "full gate G2"; it is the same row, and D-1284 removed it. The step numbers 2 and 3 are
kept as before.

Basis of the step 2 realistic worst: per machine overhead 16.5 minutes (before the remote at most 5.6, remote set-up
at most 7.65, download 0.2, termination at most 2.9; model prereg 12.2) plus 7 x 9.44 = 66.1 minutes, 82.6 billed
minutes, 1.78 USD a machine. Controller bound 12 + 100 + 45 + 4 = 161 minutes, 3.46 USD a machine (6.92); hard bound
(cap less the 10-minute reserve) 3.56 (7.12). On the unscaled 6.29 basis the expected is about 60.5 minutes, 1.30 a
machine (2.60). Every figure assumes up to 60 pairs and 120 JUDGE calls a document.

Money: hard limit 750 USD (D-1164, config/loop_spend_limits.json: baseline 197 plus remaining limit 553), held for
the machines by the guard, watchdog and reaper. Rule 4 (G-1600, G-1605, D-1164): rented-machine and API spend count
together under 750. Spend recorded 711.07 (D-1280's addendum 5cb6433b: 739.39 after a realistic-worst plan of
28.32). 711.07 is the spend guard's rented-machine total: tools/loop_budget_guard.check counts the Lambda ledgers
through instance_reaper.ledger_view, and its cloud_spend_refusal reads the API spend store only to refuse, adding
nothing to the total ("the API spend ... never counts toward Lambda's", D-S121); config/loop_spend_limits.json says
the same ("Lambda spend only"). So 711.07 holds no API spend. At launch the lead reads the API spend since the D-1164
reading (the provider credit drop, the causal cloud read's actual spend included) and writes it as a TO_FILL 6 value;
the launch holds (no launch, a FOR_SECKIN Bilgi line) if the guard's total + that API spend + this plan's worst case
(33.5933 = 26.82 + 3.00 + 3.7733) exceeds 750. That plan counted this run at 7.55 plus 1.50 (row 1, removed by D-1284) and held no cloud cap and no retry.
The plan's worst case now:
- Lambda: dev36 8 x 1.53 = 12.24, relaunch 1.53, storage 0.50, this run's two machines 7.55 cap, causal Shimmer pass
  5.00 cap: 26.82;
- this run's cloud arm: 3.00 cap;
- this run's retry line: 3.7733 (at most one machine retry in all for the run; a second failed part gets none);
- total: 711.07 + 26.82 + 3.00 + 3.7733 = 744.6633, about 744.66, under 750 (5.34 left for the API spend since
  D-1164 and any guard movement; the launch rule above holds it).
The live session is not sized here: it is sized afterwards from the guard's reading (G-0135; D-1255 (4)). Each
launch is under the 50 USD step pre-approval (D-1127). D-1088 is cited only for its procedure (one Fable fix, one
retry); its 80 USD is an API generator total, not a machine cap. If a guard reading at launch time would pass 750
this run waits (section 6, failure outcomes). Nothing heavy on the laptop (rule 25).

## 8. Who scores, and the pins

Role B, once, at the read time (the lead opens no reply or interim score before it), every scoring tool run from
one scorer bundle of afe646b6ea48115135e358e4b2efdab6aaadfa62 (tree d03e0e446135055615c493c1e394f612da861412; the
lead tip carrying the n41 reading, the split reader, the cloud rows copy and the cd_fresh_60_n41_14 entry) in role
B's own store, called SCORE_WT below (section 8.1, step S1). Every file in the table below has the same blob at
afe646b6 as at 35ecbe91 except newpools_read.py (9f9d838a at afe646b6), config/cloud_reference_sets.json (bcd678f2
at afe646b6) and the two files new since 35ecbe91 (cd_split_counts.py, cd_cloud_rows_capture.py). The tools:
rows_capture.py, fallback_read_v2.py, newpools_read.py with a new reading for
cd_fresh_60_n41_14, quote_read.py, a cloud_rows_capture copy taking that reading, cd_fresh_paired.py, cd_fresh_classes.py,
budgeted_score.py (a668d50f), gate_score.py, the D-920 coverage scorer and the no-space count reader. Blob SHA-256 at
35ecbe91 (LF bytes of the commit), with the change since the model prereg's commit ad02d099:

| File | SHA-256 at 35ecbe91 | Since ad02d099 |
|---|---|---|
| benchmark/baselines/quote_read.py | dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc | unchanged |
| benchmark/baselines/b1_prompt.json | 1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee | unchanged (contradoc entry as at e9cccd28) |
| config/shimmer_system.json | dc83e722791db18e6ba503ff39782832a525e603a9297986477a20e3edd81a50 | unchanged |
| benchmark/baselines/gate_score.py | 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957 | unchanged |
| benchmark/baselines/fallback_read_v2.py | 195b5ceb76b7fcc561c5a69c49601c2081f41772d8f943d0df56d5bf0bd89cea | unchanged |
| benchmark/baselines/fallback_read.py | 21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa | unchanged |
| benchmark/baselines/beta_read.py | eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67 | unchanged |
| benchmark/baselines/newpools_read.py | e2b8ba296885f28d7a61e28340ee3f7100b71576320cc06cff1ee4e9fd1e861f at 35ecbe91 (no n41 reading); 9f9d838a011743ecd642c823469b0df482095be5f96e22a57683abdb1a45942d at afe646b6, the one used | changed at merge 4c3677da: reading np_cd_n41_14 added |
| benchmark/baselines/budgeted_score.py | a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34 | unchanged |
| benchmark/baselines/cd_fresh_paired.py | 6850889997a46358a39aca316065e483980efc26b56efe60291a72b6d8300894 | unchanged (checks a291a51d) |
| benchmark/baselines/cd_fresh_classes.py | 6ebf84dc6c328c9398dc6a51a1943bba25763a2effca66109809f5efc17a7bb4 | unchanged (checks c4b3e80f) |
| config/cloud_reference_sets.json | bcd678f2bd167b9bd39b58b2dea4a795e9fc39f4e791953174352681eb794bdd at afe646b6, the one used (63933df5 at 35ecbe91) | the cd_fresh_60_n41_14 entry added under D-1283 (afe646b6); the cloud arm and the scorers read the afe646b6 file |
| benchmark/baselines/cloud_reference.py | 018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41 at afe646b6 | the cloud arm's runner (section 6) |
| benchmark/baselines/cd_split_counts.py | 719ffd5587a0bc938d2459a634ed5fcbd754b647f6106e79fa53df452be324a9 at afe646b6 | new at merge 4c3677da (checks 8085843a) |
| benchmark/baselines/cd_cloud_rows_capture.py | 0690af2ba2b0d82ac4537e99a925d30c0caa3101d1c232690b22189fb74f3d65 at afe646b6 | new at merge 4c3677da (checks 500623d0) |
| tools/loop/cd_fresh_launch_gate.py | 7655ec042b13309020814bf0553ece93a7f1f24187673e3e7d35d25c605950fd | unchanged |
| tools/coverage_check.py | c3139a6eeaa8639adec213483d425f5c9cc814314b811f453b5f375cb30230df | changed (was af2576fb): docstring only, 65e9a907 |
| tools/contradoc_leaning.py | 4718178464ea70f2affb7f7d80f88dcdd5ffb30dd7108d9b9e2af0e55bb1e6b0 | changed (was 6ea755bc): docstring only, a639d311 |
| scripts/passage_pairs.py | 0788ca3ad6ce519cbd6dd059779c610fe82fcb27c06dd4d3ef773b13be23e11b | changed (was a306044e): D-1277 fixes (2), (3), split stamp, no-space cut count |
| scripts/sentence_split.py | 183913de101e11554b64c386cb775914a0938571a3c4a194271640e4a739aac8 | changed (was 4bc1aa63): D-1277 fix (2), no_space_ends |
| scripts/choice_decision.py | a925e45b5feb34657345e499499fb21835502de5897174da0d24e7830eb776f0 | changed (was 3d2080b1): D-1277, bfb6a6f0 |
| tools/loop/light_run.py | a7c40f854a6283cc8a8405a7b80404c21d756efdcc0e76c221749e58ec55c838 | changed (launch blob fd87235d): 8602a7a1, 76d4eec3 (section 6) |
| tools/loop/light_remote.py | 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 | unchanged |

Outside git, pinned by hash: rows_capture.py 54b7d954aa02f5069bfc0fcac0b7091388ee6e08f3dc20a930683ded31d80ecb
(role B's copy, as in the model prereg; confirmed by role B, both of its copies equal, CDFRESH_N41_STAGE, TO_FILL 7
filled); the D-920 coverage scorer score_untouched.py 159553d9 with bscore_common.py 8db8f31c (section 5); the old
cloud_rows_capture copy external/s05/CD_FRESH_60/score/cloud_rows_capture.py 6d572295 takes only np_cd_first20 and
np_cd_first40 and is not used here: the copy taking the new reading is FILLED, in the tree (next sentence). In the tree since
merge 4c3677da (builder/cd-n41-reading, 7bff134f and b59c532c, one Opus MERGE-OK), SHA-256 of the git blobs:
the no-space and coverage count reader benchmark/baselines/cd_split_counts.py 719ffd55 (checks
cd_split_counts_checks.py 8085843a, 17 clean, 4 neutralisations fail), which reads `split.no_space_cuts` and refuses
unstamped rows, unknown rules and any split but passage_pairs.split_stamp() or the one named with --split; the
cd_fresh_60_n41_14 reading in benchmark/baselines/newpools_read.py 9f9d838a (checks newpools_read_checks.py
bcb3f4a8); the cloud rows copy taking it, benchmark/baselines/cd_cloud_rows_capture.py 0690af2b (checks
cd_cloud_rows_capture_checks.py 500623d0, 18 clean, 3 neutralisations fail). Role B runs these from the afe646b6
bundle (section 8.1). The lead takes figures only from role B's hand-back.

Gate line beside every figure (G2 does not run, D-1284): "single checks only at 35ecbe91 (840 to 844, 546, 809 to
816, 495 to 499; 325 its known red); check 339 PASS 191 of 191 at the lead tip for the set entry; no full gate",
said plainly.

### 8.1 Scoring commands, in this order (role B; one request placed at the read time)

Placeholders: `<IN>` = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\` (the lead's copy of
section 6); `<WORK>` = a new folder of role B's own, `<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\`;
`<SCORE_WT>` = role B's worktree of afe646b6 (step S1); `<BSCORE>` = role B's folder holding score_untouched.py
159553d9 and bscore_common.py 8db8f31c (checked by SHA-256; the lead copies external/s05/R2_ROLE_STARTS/BSCORE's pair
into `<IN>\tools\` if role B holds none); `<SET14>` = role B's
`_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json` (3d04511a); `<STAGED>` = role B's
`_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged`; `<KEYS>` = role B's own key paths of the 14 documents (its sealed
pool), each its own argument, never printed and never in `_xfer`, also written as a JSON list to
`<WORK>\KEYS_N41.json`; `<WORK>\BUNDLE_TO_ID.json` = {bundle: {"item_id", "document_id"}} for cd_fresh_60_41 to _54
and `<WORK>\TIERS_N41.json` = {item id: tier (0, 1 or 2, an integer)}, both copied from role B's own CDFRESH_DRAW
records (never printed, never in `_xfer`); `<M1>`, `<M2>` = `<IN>\runs\m1\<run id>`, `<IN>\runs\m2\<run id>` (the first run that launched; the absent path
`<IN>\runs\none` when a part never launched; a guard-refused attempt still leaves a run folder (light_run makes it
before the guard is asked), known by `machine` null and a GuardRefusal in `timing.error` of its
light_run_summary.json: it is never copied and never counts as the first run);
`<M1R>`, `<M2R>` = `<IN>\runs\m1_r2\<run id>`, `<IN>\runs\m2_r2\<run id>` when a retry ran, else the absent path
`<IN>\runs\none`; `<CLOUD>` = `<IN>\cloud\cd_n41_14_judge_reason`, `<CLOUDR>` = `<IN>\cloud\cd_n41_14_judge_reason_r2`
when the cloud retry ran. Every command through `py -3.12 -X utf8`, one command a Bash call, no environment prefix,
SHIMMER_MAIN_CHECKOUT unset. Each runs once; a non-zero exit is recorded, not re-run (the D-1088 re-placement of
section 5 point 1 only for a mechanical fault, before any figure).

Missing arm or document (rule 20), for every step below: no step STOPs because a machine is not back, a retry did not
run, or a document has no run or reply. Such documents go through the scorers' `--missing-*` lists and count F at
N 14. When a whole arm has no rows (the cloud never ran or its model was retired, or a local arm is absent because S6
refused), that arm's figures are fixed by arithmetic, with no scorer call for that arm: C 0, W 14, A 0, F 14,
full-coverage accuracy 0, BA 0, coverage 0, written in the result with the reason. For S9 and S10, which refuse a
file with an arm of no rows, the absent arm is given as a placeholder rows file written by S7b (14 rows of that arm,
reason "missing" for a local arm, outcome F for the cloud, labelled "placeholder, arm absent: <reason>") and all 14
of its item ids in its `--missing-*` list, so the scorer sets every one F whatever the row says; the other arms'
figures and the comparisons between them are unchanged by it. An absent cloud arm's comparisons ((d) against cloud,
B1 against cloud) still get their outcome words under rules 20 and 21, and the gate line then reads
`cloud_gold_agrees 0 of 14` (the placeholder rows carry no gold); both facts are stated beside the figure.

Arms: the codes the scripts and scorers use map to the arms this prereg reports as follows: `a_shimmer` = pipeline
alone (B3 without composition, beside, never the headline); `d_quote_fallback` = (d) quote-checked Shimmer, the
headline; `b_b1` = B1, bare model; `e_cloud` = cloud reference. `c_fallback` (B3 falling back to B1 without the quote
check, written by rows_capture) is not a reported arm: it gets no figure, no missing list and no budgeted row. Each
reported arm has its own missing list from S7a: MISSING_A, MISSING_D, MISSING_B1, MISSING_CLOUD. No scorer takes a
pipeline-alone list: MISSING_A is written for the record, and pipeline-alone gaps count F through rows_capture's
local_outcome and the S11 fill. S10 passes `--arms d_quote_fallback,b_b1` so `c_fallback` gets no figure there.
A part whose both arms exit non-zero on the machine, with no retry left, has no selected run and gives the "not
back" fault: its items are F and the comparisons are "not a reading", as for a machine not back.

Selection after a retry (section 4, retry rule): for each item and arm the first run's folder is used when its
`results\run_results.json` holds a row of that item and arm with exit_code 0; else the retry's folder when its row
has exit_code 0; else none (F). S3 writes the selection; S5 to S7 read only the selected folder per item. The cloud
read takes `<CLOUD>`, and `<CLOUDR>` only for prompts unanswered in `<CLOUD>` (S7).

- S0 (lead, before placing): `git branch xfer/cdn41-score-afe646b6 afe646b6ea48115135e358e4b2efdab6aaadfa62`, then
  `git bundle create <IN>\shimmer_cdn41_score.bundle xfer/cdn41-score-afe646b6 ^31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`
  (role B holds 31c856c3 as refs/remotes/lead/n41-31c856c3 since CDFRESH_N41_STAGE; it is an ancestor of afe646b6)
  and `git bundle verify`; not pushed. The lead copies (section 6) the first runs to `<IN>\runs\m1\`, `<IN>\runs\m2\`,
  any retry run to `<IN>\runs\m1_r2\`, `<IN>\runs\m2_r2\`, the cloud run folder to `<CLOUD>` (and `<CLOUDR>`), the cloud
  prompts file used to `<IN>\cloud\`, the five scripts below as `<IN>\tools\n41_select.py`, `n41_faults.py`,
  `n41_inputs.py`, `n41_missing.py`, `n41_budgeted_rows.py` (their SHA-256 written in the request), and writes `<IN>\MANIFEST.json` last. A machine not
  back is copied as it stands or not at all.
- S1: `git bundle verify <IN>\shimmer_cdn41_score.bundle`; `git fetch <IN>\shimmer_cdn41_score.bundle
  refs/heads/xfer/cdn41-score-afe646b6:refs/remotes/lead/cdn41-score`; `git rev-parse` must print
  afe646b6ea48115135e358e4b2efdab6aaadfa62 and tree d03e0e446135055615c493c1e394f612da861412; a new detached
  worktree of it, LF bytes, is `<SCORE_WT>`.
- S2: hashes in `<SCORE_WT>` against section 8's table (any difference: STOP), `<BSCORE>`'s two files, the five
  scripts, `<STAGED>` against its staged_digests.json c85d60ed, and `<WORK>\rows_capture.py` 54b7d954 after copying it in.
- S3, selection, then faults, from run metadata only (no reply). First the selection:
  `<IN>\tools\n41_select.py <M1> <M2> <M1R> <M2R> <WORK>\SELECTED_RUNS.json`
  then the faults, read only from the runs SELECTED_RUNS.json uses (a failed first run whose retry was selected is
  not read, so it adds no fault; a part with no selected run is one "not back" fault):
  `<IN>\tools\n41_faults.py <WORK>\SELECTED_RUNS.json <WORK>\FAULTS_N41.json`
  It checks, per used run, `machine.instance_type` gpu_1x_a10, `commit` and the `plan.json` commit
  35ecbe911bae93f576e1f5553f4d3343c1e661e1, `remote_exit` present; it counts `timing.stopped_at_deadline` and non-zero
  exits. Any fault gives S9 `--not-a-reading "<fault text>"`.
- S4: fixture proofs from `<SCORE_WT>`, last line of each reported, a failed check is a STOP:
  `<SCORE_WT>\benchmark\baselines\newpools_read_checks.py`, `cd_fresh_paired_checks.py`, `cd_fresh_classes_checks.py`,
  `budgeted_score_checks.py`, `cd_split_counts_checks.py`, and `cd_cloud_rows_capture_checks.py <SCORE_WT>`.
- S5, inputs (WORK only), one command:
  `<IN>\tools\n41_inputs.py <SCORE_WT> <WORK> <SET14> <STAGED> <WORK>\SELECTED_RUNS.json <WORK>\BUNDLE_TO_ID.json <WORK>\KEYS_N41.json <WORK>\TIERS_N41.json`
  It writes `B3_RUNS_N41.json`, `B3_RUN_DIRS\<document id>\` for all 14 set documents (a copy of the resolved B3 run,
  or empty when none), `doc_text_n41\`, `PLAN_N41.json`, `GOLD_N41.json`, `CLASSES_N41.json` and `NOT_SURE_FORMS.json`,
  and prints counts only. It never stops for a missing run; it stops only when the set file, the bundle map and the
  14 bundles disagree, or a set item gets no gold or two.
- S6, the local reading (k = 1; newpools_read.py reading np_cd_n41_14 through quote_read and fallback_read_v2):
  `<WORK>\rows_capture.py <SCORE_WT> fallback_read_v2 np_cd_n41_14 <WORK>\ROWS_N41_LOCAL.jsonl newpools quote read --plan <WORK>\PLAN_N41.json --k 1 --out <WORK>\N41_QUOTE_REPORT.json`
- S7, the cloud reading (k = 1), when the cloud ran:
  `<SCORE_WT>\benchmark\baselines\cd_cloud_rows_capture.py <SCORE_WT> <WORK>\ROWS_N41_CLOUD.jsonl e_cloud cloud --reading np_cd_n41_14 --set-file <SET14> --keys <KEYS> --cloud-prompts <IN>\cloud\<prompts file the run used> --cloud-reason <CLOUD> --k 1 --out <WORK>\N41_CLOUD_REPORT.json`
  When `<CLOUDR>` exists the same command is given `--cloud-reason <CLOUDR>`, `<WORK>\ROWS_N41_CLOUD_R2.jsonl` and
  `<WORK>\N41_CLOUD_REPORT_R2.json`, and the cloud rows used are those of `ROWS_N41_CLOUD.jsonl` with outcome C, W or A (a reply),
  and for every other item the row of `ROWS_N41_CLOUD_R2.jsonl`, written by
  `py -3.12 -X utf8 -c "import json,sys; a=[json.loads(x) for x in open(sys.argv[1],encoding='utf-8') if x.strip()]; b={r['item_id']: r for r in (json.loads(x) for x in open(sys.argv[2],encoding='utf-8') if x.strip())}; keep={r['item_id']: r for r in a if r['outcome'] in ('C','W','A')}; out=[keep.get(i) or b.get(i) for i in sorted(set(keep)|set(b)|{r['item_id'] for r in a})]; out=[r for r in out if r]; f=open(sys.argv[3],'x',encoding='utf-8',newline='\n'); [f.write(json.dumps(r,sort_keys=True)+'\n') for r in out]; f.close(); print(len(out),'rows; from the retry',sum(1 for r in out if r['item_id'] not in keep))" <WORK>\ROWS_N41_CLOUD.jsonl <WORK>\ROWS_N41_CLOUD_R2.jsonl <WORK>\ROWS_N41_CLOUD_SEL.jsonl`
  (an item with a first-run row of outcome F and no retry row keeps no row and goes to MISSING_CLOUD);
  `ROWS_N41_CLOUD_SEL.jsonl` then stands for `ROWS_N41_CLOUD.jsonl` in S7a, S9 and S10.
  S7a, the no-reply lists, from the rows files only, one per reported arm:
  `<IN>\tools\n41_missing.py <SCORE_WT> <WORK> <SET14>`
  It writes `MISSING_A.txt` (a_shimmer: no row or reason "missing"), `MISSING_D.txt` (d_quote_fallback: no row, reason
  "missing", or reason "abstain" whose source reason, b1_reason else shimmer_reason, is "missing": the no-reply form
  cd_fresh_classes.local_outcome's docstring at afe646b6 describes for rows_capture 54b7d954), `MISSING_B1.txt` (b_b1:
  no row or reason "missing") and `MISSING_CLOUD.txt` (no e_cloud row: a prompt never sent or not answered by the cap
  or a stop); one comma-separated line each, empty when none, counts printed only. Each is F at N 14 (section 2).
  Listing the abstain-with-missing-source rows changes no figure: local_outcome already counts them F, and a listed
  document is set F by the scorers either way.
  S7b, only for an arm with no rows (the missing-arm rule above): its placeholder rows file
  `<WORK>\ROWS_N41_LOCAL_PH.jsonl` (both local arms absent: 14 rows each of d_quote_fallback and b_b1, reason
  "missing", reading np_cd_n41_14) or `<WORK>\ROWS_N41_CLOUD_PH.jsonl` (14 rows of e_cloud, outcome F, benchmark
  np_cd_n41_14), which S9 and S10 take in place of the absent file, and its missing list set to all 14 item ids.
- S8, the no-space cut count and pair coverage:
  `<SCORE_WT>\benchmark\baselines\cd_split_counts.py --runs <WORK>\B3_RUN_DIRS --classes <WORK>\CLASSES_N41.json --out <WORK>\N41_SPLIT_COUNTS.json`
  (no `--split`: the shipped stamp of afe646b6, which equals 35ecbe91's; an empty document folder counts as a
  document with no pair rows.) Then the D-920 coverage line, after
  `py -3.12 -c "import os; os.makedirs(r'<WORK>\coverage_n41')"`, with the labels built from the 14 set ids, never
  from the folders present:
  `py -3.12 -X utf8 -c "import sys,json; from pathlib import Path; sys.path.insert(0, r'<BSCORE>'); import bscore_common as C; import score_untouched as S; C.load_code(r'<SCORE_WT>'); import gate_score as G; m=S.load_mods(); docs=sorted(set(G.set_items(r'<SET14>','contradoc')[1].values())); labels=[{'document_id': d, 'class': 'NONE', 'basis': 'silent'} for d in docs]; counts, code = S.coverage(m['coverage_check'], labels, Path(r'<WORK>\B3_RUN_DIRS'), r'<WORK>\coverage_n41', 'n41', 0.95, m['contradoc_leaning']); print(len(docs), 'documents'); print(json.dumps(counts, sort_keys=True)); print('coverage exit', code)"`
  (every row starts silent; judged_state at 0.95 makes it post_hoc_threshold or judged_absence, else not answered;
  a document with an empty folder counts not answered; a gate line, never in place of a figure.)
- S9, paired comparisons:
  `<SCORE_WT>\benchmark\baselines\cd_fresh_paired.py --reading np_cd_n41_14 --local <WORK>\ROWS_N41_LOCAL.jsonl --cloud <WORK>\ROWS_N41_CLOUD.jsonl --expect-n 14 --set-ids <SET14> --missing-d <MISSING_D> --missing-b1 <MISSING_B1> --missing-cloud <MISSING_CLOUD> --never-run-local "" --never-run-cloud "" --out <WORK>\N41_PAIRED.json`
  plus `--not-a-reading "<reason>"` only when S3 listed a fault or S6 or S7 refused. `--faults` is never given.
- S10, per-class figures:
  `<SCORE_WT>\benchmark\baselines\cd_fresh_classes.py --reading np_cd_n41_14 --local <WORK>\ROWS_N41_LOCAL.jsonl --cloud <WORK>\ROWS_N41_CLOUD.jsonl --set-ids <SET14> --expect-n 14 --gold <WORK>\GOLD_N41.json --expect-counts 13,1 --not-sure-forms <WORK>\NOT_SURE_FORMS.json --missing-d <MISSING_D> --missing-b1 <MISSING_B1> --missing-cloud <MISSING_CLOUD> --never-run-local "" --never-run-cloud "" --arms d_quote_fallback,b_b1 --out <WORK>\N41_CLASSES.json`
- S11, rule 21, the headline:
  `<IN>\tools\n41_budgeted_rows.py <WORK> <SCORE_WT> <SET14>`
  then
  `<SCORE_WT>\benchmark\baselines\budgeted_score.py score --rows <WORK>\ROWS_N41_BUDGETED.jsonl --seed 20261203 --gold-upper-bound --batch-out <WORK>\N41.human_batch.jsonl --key-out <WORK>\N41.human_key.private.json --out <WORK>\N41_BUDGETED_REPORT.json`
  and the batch file (no key), blind, copied to `_xfer\B_to_lead_dev\ESCALATION\BATCH_CDFRESH_N41.jsonl` (if that
  file exists already, the copy is skipped and said so). An arm absent under the missing-arm rule keeps its
  arithmetic figures; its F rows in this file give the same BA 0.
- S12: hand-back of counts, figures, digests, exit codes and the beside-every-figure lines of section 5 only.

`<MISSING_D>`, `<MISSING_B1>`, `<MISSING_CLOUD>` are the lines of the three files (`""` when empty).

The five scripts, exact text (taken from REQ-CDFRESH-SCORE-N20 steps 4, 5 and 11, REQ-NEWPOOLS-AFTER steps 4 and 5
and REQ-BUDGETED-NP step 5, written out here so nothing is improvised; role B saves each byte for byte and checks its
SHA-256 against the request):

`n41_select.py` (S3):

```python
import json
import sys
from pathlib import Path

first = {"m1": Path(sys.argv[1]), "m2": Path(sys.argv[2])}
retry = {"m1": Path(sys.argv[3]), "m2": Path(sys.argv[4])}
out = Path(sys.argv[5])
items = {"m1": ["cd_fresh_60_%d" % i for i in range(41, 48)], "m2": ["cd_fresh_60_%d" % i for i in range(48, 55)]}


def answered(run, bundle, arm):
    f = run / "results" / "run_results.json"
    if not f.is_file():
        return False
    return any(r.get("item") == bundle and r.get("arm") == arm and r.get("exit_code") == 0
               for r in json.loads(f.read_text(encoding="utf-8")))


sel = {}
for m, bundles in items.items():
    for b in bundles:
        sel[b] = {}
        for arm in ("B3", "B1"):
            sel[b][arm] = next((str(run) for run in (first[m], retry[m]) if answered(run, b, arm)), None)
with open(out, "x", encoding="utf-8") as stream:
    json.dump(sel, stream, indent=1, sort_keys=True)
n = sum(1 for b in sel for a in sel[b] if sel[b][a])
r2 = sum(1 for m in items for b in items[m] for a in ("B3", "B1") if sel[b][a] == str(retry[m]))
print("selected %d of 28 item-arms; from a retry %d; none %d" % (n, r2, 28 - n))
```

`n41_faults.py` (S3):

```python
import json
import sys
from pathlib import Path

sel = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = Path(sys.argv[2])
COMMIT = "35ecbe911bae93f576e1f5553f4d3343c1e661e1"
parts = {"m1": ["cd_fresh_60_%d" % i for i in range(41, 48)], "m2": ["cd_fresh_60_%d" % i for i in range(48, 55)]}
faults, gate = [], {"runs_used": 0, "stopped_at_deadline": 0, "nonzero_remote_exit": 0}
for m, bundles in parts.items():
    if not any(sel[b][a] for b in bundles for a in ("B3", "B1")):
        faults.append("part %s: no selected run (not back by the read time)" % m)
for run in sorted({v for b in sel.values() for v in b.values() if v}):
    gate["runs_used"] += 1
    s_path, p_path = Path(run) / "light_run_summary.json", Path(run) / "plan.json"
    s = json.loads(s_path.read_text(encoding="utf-8")) if s_path.is_file() else {}
    p = json.loads(p_path.read_text(encoding="utf-8")) if p_path.is_file() else {}
    if (s.get("machine") or {}).get("instance_type") != "gpu_1x_a10":
        faults.append("a selected run ran on a machine type other than gpu_1x_a10")
    if s.get("commit") != COMMIT or p.get("commit") != COMMIT:
        faults.append("a selected run's commit or plan commit is not 35ecbe91")
    if s.get("remote_exit") is None:
        faults.append("a selected run is not back by the read time (no remote_exit)")
    elif s.get("remote_exit") != 0:
        gate["nonzero_remote_exit"] += 1
    if (s.get("timing") or {}).get("stopped_at_deadline"):
        gate["stopped_at_deadline"] += 1
faults = sorted(set(faults))
with open(out, "x", encoding="utf-8") as stream:
    json.dump({"faults": faults, "gate": gate}, stream, indent=1, sort_keys=True)
print("faults %d; runs used %d; stopped at deadline %d; non-zero remote exit %d"
      % (len(faults), gate["runs_used"], gate["stopped_at_deadline"], gate["nonzero_remote_exit"]))
for f in faults:
    print("fault: " + f)
```

`n41_inputs.py` (S5):

```python
import hashlib
import json
import shutil
import sys
from pathlib import Path

wt, work, set14, staged, selected, bmap, keys_file, tiers_file = (Path(a) for a in sys.argv[1:9])
sys.path[:0] = [str(wt / "tools"), str(wt / "scripts"), str(wt / "benchmark" / "baselines"),
                str(wt / "benchmark" / "adapters")]
import beta_read
import gate_score
import judge_read
import miss_diagnosis

B1_FORM = "06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31"
sel = json.loads(selected.read_text(encoding="utf-8"))
ids = json.loads(bmap.read_text(encoding="utf-8"))
listed = gate_score.set_items(str(set14), "contradoc")[1]
if not (len(listed) == 14 and sorted(sel) == sorted(ids)
        and sorted(v["item_id"] for v in ids.values()) == sorted(listed)
        and all(listed[v["item_id"]] == v["document_id"] for v in ids.values())):
    sys.exit("STOP: the set file, the bundle map and the 14 bundles disagree")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(name, value):
    with open(work / name, "x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=1, sort_keys=True)


runs_root, unpack, texts = work / "B3_RUN_DIRS", work / "b3_unpack", work / "doc_text_n41"
texts.mkdir()
b3_runs, b1_pass, left_out = {}, [], 0
for b in sorted(sel):
    doc = ids[b]["document_id"]
    (runs_root / doc).mkdir(parents=True)
    if sel[b]["B3"]:
        got = miss_diagnosis.resolve_run(str(Path(sel[b]["B3"]) / "results" / "evidence" / b / "B3"), str(unpack / b))
        if got["run_dir"]:
            shutil.copytree(got["run_dir"], runs_root / doc, dirs_exist_ok=True)
            b3_runs[doc] = str(runs_root / doc)
    if sel[b]["B1"]:
        run = Path(sel[b]["B1"]) / "results" / "evidence" / b / "B1" / "b1" / "groups"
        prompts = staged / b / "b1" / "replay_prompts.json"
        meas = run / "replay_measurement.json"
        value = json.loads(meas.read_text(encoding="utf-8")) if meas.is_file() else {}
        if value.get("complete") is True and value.get("prompts_sha256") == sha(prompts):
            b1_pass.append([str(prompts), str(run)])
        else:
            left_out += 1
    context = sorted((staged / b / "workload" / "context").glob("*.md"))
    if len(context) != 1:
        sys.exit("STOP: a staged bundle does not hold exactly one context file")
    shutil.copyfile(context[0], texts / (doc + ".md"))
keys = json.loads(keys_file.read_text(encoding="utf-8"))
write("B3_RUNS_N41.json", b3_runs)
write("PLAN_N41.json", {"sets": [{"reading": "np_cd_n41_14", "set_file": str(set14), "keys": keys,
                                  "b3_runs": str(work / "B3_RUNS_N41.json"), "b1_pass": b1_pass,
                                  "doc_text_dir": str(texts)}]})
scratch = work / "gold_scratch"
scratch.mkdir()
kmap = beta_read._keys_of(listed, beta_read.keys_by_document(keys))
scored = judge_read.label_rows([{"document_id": listed[i], "item_id": i, "label": None} for i in sorted(listed)],
                               kmap, str(scratch), set(), "budgeted_gold")
spec = gate_score._adapter("contradoc").SPEC
tiers = json.loads(tiers_file.read_text(encoding="utf-8"))
gold = {}
for r in scored:
    if r["item_id"] in gold:
        sys.exit("STOP: a set item got two gold labels")
    gold[r["item_id"]] = {"gold": spec.label(r["gold"]), "tier": int(tiers[r["item_id"]])}
if sorted(gold) != sorted(listed):
    sys.exit("STOP: a set item got no gold label")
write("GOLD_N41.json", gold)
write("CLASSES_N41.json", {listed[i]: g["gold"] for i, g in gold.items()})
write("NOT_SURE_FORMS.json", {"B3": {"present": False, "option_sha256": None},
                              "B1": {"present": True, "option_sha256": B1_FORM},
                              "cloud": {"present": True, "option_sha256": B1_FORM}})
per_class = {}
for g in gold.values():
    per_class[g["gold"]] = per_class.get(g["gold"], 0) + 1
print("documents 14; B3 runs %d; B1 passes %d, left out %d; class counts %s"
      % (len(b3_runs), len(b1_pass), left_out, sorted(per_class.values(), reverse=True)))
```

`n41_missing.py` (S7a):

```python
import json
import sys
from pathlib import Path

wt, work, set14 = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path[:0] = [str(wt / "benchmark" / "baselines"), str(wt / "tools"), str(wt / "scripts")]
import gate_score

items = sorted(gate_score.set_items(str(set14), "contradoc")[1])


def lines(name):
    path = work / name
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.is_file() else []


local = lines("ROWS_N41_LOCAL.jsonl")
cloud = lines("ROWS_N41_CLOUD_SEL.jsonl" if (work / "ROWS_N41_CLOUD_SEL.jsonl").is_file() else "ROWS_N41_CLOUD.jsonl")


def missing_local(arm, abstain_source):
    by = {r["item_id"]: r for r in local if r.get("arm") == arm}
    out = []
    for i in items:
        r = by.get(i)
        if r is None or r.get("reason") == "missing" or (
                abstain_source and r.get("reason") == "abstain"
                and (r.get("b1_reason") or r.get("shimmer_reason")) == "missing"):
            out.append(i)
    return out


answered_cloud = {r["item_id"] for r in cloud if r.get("arm") == "e_cloud"}
lists = {"MISSING_A.txt": missing_local("a_shimmer", False), "MISSING_D.txt": missing_local("d_quote_fallback", True),
         "MISSING_B1.txt": missing_local("b_b1", False),
         "MISSING_CLOUD.txt": [i for i in items if i not in answered_cloud]}
for name, ids in lists.items():
    with open(work / name, "x", encoding="utf-8", newline="\n") as stream:
        stream.write(",".join(ids) + "\n")
    print("%s %d" % (name, len(ids)))
```

`n41_budgeted_rows.py` (S11):

```python
import json
import sys
from pathlib import Path

work, wt, set14 = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path[:0] = [str(wt / "benchmark" / "baselines"), str(wt / "tools"), str(wt / "scripts")]
import cd_fresh_classes
import gate_score

items = sorted(gate_score.set_items(str(set14), "contradoc")[1])
gold = json.loads((work / "GOLD_N41.json").read_text(encoding="utf-8"))
rows, seen = [], set()


def add(item, arm, outcome):
    if (item, arm) in seen or item not in gold:
        sys.exit("STOP: an item twice in one arm, or an item outside the set")
    seen.add((item, arm))
    rows.append({"item_id": item, "arm": arm, "outcome": outcome, "gold": gold[item]["gold"],
                 "benchmark": "np_cd_n41_14"})


def lines(name):
    path = work / name
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.is_file() else []


REPORTED = ("a_shimmer", "b_b1", "d_quote_fallback", "e_cloud")
for r in lines("ROWS_N41_LOCAL.jsonl"):
    if r["arm"] not in REPORTED:
        continue
    add(r["item_id"], r["arm"], cd_fresh_classes.local_outcome(r["reason"], r.get("b1_reason") or r.get("shimmer_reason")))
for r in lines("ROWS_N41_CLOUD_SEL.jsonl" if (work / "ROWS_N41_CLOUD_SEL.jsonl").is_file() else "ROWS_N41_CLOUD.jsonl"):
    add(r["item_id"], r["arm"], r["outcome"])
for arm in REPORTED:
    for i in items:
        if (i, arm) not in seen:
            add(i, arm, "F")
with open(work / "ROWS_N41_BUDGETED.jsonl", "x", encoding="utf-8", newline="\n") as stream:
    for r in rows:
        stream.write(json.dumps(r, sort_keys=True) + "\n")
for arm in sorted({r["arm"] for r in rows}):
    c = {k: sum(1 for r in rows if r["arm"] == arm and r["outcome"] == k) for k in "CWAF"}
    print("%s N %d C %d W %d A %d F %d" % (arm, sum(c.values()), c["C"], c["W"], c["A"], c["F"]))
```

In n41_budgeted_rows.py `ROWS_N41_LOCAL.jsonl` and `ROWS_N41_CLOUD.jsonl` are the real rows files (or the S7 selected
cloud file), never S7b's placeholders: an absent arm gets its 14 F rows from the last loop.

## TO_FILL before FINAL

1. FILLED (D-1282): 35ecbe91, tree 675214f4, carrying 65e9a907; label "new Shimmer 35ecbe91" (section 3).
2. FILLED: (a) b89fcfac; (b) cb65ab7d; (c) passage_pair 0.95, sentence_end.no_space_min_letters 3, coverage
   {1, true, 2, 60}, fix (6) code only; row fields `coverage`, `split` and `split.no_space_cuts` (section 3).
3. FILLED (role B hand-back CDFRESH_N41_STAGE, 3 Dec 04:43, CDFRESH_N41_STAGE.json 40d42328): 14 documents, 13
   positive and 1 negative; tier 0: 0 and 0; tier 1: 12 positive, 0 negative; tier 2: 1 positive, 1 negative (the
   _41 to _60 check reproduced 19 and 1). Majority floor 0.9286, minority floor 0.0714, `--expect-counts 13,1`. With
   one negative, every negative-class figure is a single document: reported, never read as a rate.
4. FILLED (role B hand-back CDFRESH_N41_STAGE, pinned runner
   cdn41_stage_run.py 432fdbb6 from bundle 31c856c3): staged folder `_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged`
   (14 bundles, 42 members, 14 items, multi_round 0; 70 files checked against staged_digests.json c85d60ed, 0
   differing); B1 items 14, replay prompts 28; passes_cd_n41_14.json 3ba37325 (equal to the expected CD_FRESH_60
   passes digest); set_ids.json 3d04511a, b1_prompts.json 0d92661c (28 prompts, 14 judge_direct and 14
   judge_reason, label-like fields 0); pins document_ids joined 481097b4, lines a17d968f, item_ids joined 2b35f8ef,
   lines 926e1899, declared_set ok; token counts: chars total 197590, largest prompt 9986, largest document 19807.
   Not-sure forms: B1 and the cloud carry the same option (06be3f2d, 9 chars); B3's conventions offer none, so B3
   and B1 are not like for like on abstention, said beside every figure (section 5, the beside-every-figure list). The
   config/cloud_reference_sets.json entry cd_fresh_60_n41_14 (role B fragment a3f7f076, source line by the lead)
   added under D-1283, file now bcd678f2; check 339 alone: PASS, 191 of 191 (with cloud_reference_checks.py adding cd_fresh_60_n41_14 to its pinned shipped-set list, as D-1211 did for first20 and first40; without that line 339 fails 180 of 191, the baseline passes 191); newpools_read_checks.py 129 clean on the new entry. Install lock
   external/s05/LIGHT_RUN/install.lock 2e585327 (the lead's copy, unchanged; role B holds none); the light-path pin
   is the existing external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json 56eedc87, checked by SHA-256 before the launch (a
   different pin: stop, no launch, a FOR_SECKIN line; section 6). The staged folder names are the item ids
   cd_fresh_60_41 to _54 (section 6). The new reading for cd_fresh_60_n41_14 in newpools_read.py and a cloud_rows_capture copy taking it:
   FILLED (merge 4c3677da, hashes and check lines in section 8). (light_run and light_remote blobs at 35ecbe91:
   FILLED, section 6.)
5. FILLED: quote_read.py dab9b6f4 (named by shimmer_system.json dc83e722), b1_prompt.json 1ae97a76, B1's not-sure
   form 06be3f2d (section 5); the cloud's the same 06be3f2d and B3's none, confirmed by role B (TO_FILL 4).
6. API credit left at launch, the causal cloud read's actual spend, the cloud plan's worst case, the deprecation
   reading date, the pricing page's date read, and the FOR_SECKIN.md heading for this run (its text, passed as
   `--seckin-approved`, with the one line "Onay: kural 4, D-1164 (<time>)" under it; section 6); the API spend since
   the D-1164 reading (provider credit drop, the causal cloud read included; section 7); the cloud prompts file used
   (role B's `b1_prompts.json` 0d92661c or the lead's gate-prompts rebuild, with its SHA-256; section 6).
7. FILLED (section 8 table, section 5 coverage rule): every tracked scorer and reader at 35ecbe91, and the
   D-920 scorer score_untouched.py 159553d9 with bscore_common.py 8db8f31c; the no-space count reader
   cd_split_counts.py 719ffd55 (merge 4c3677da, section 8); role B's rows_capture.py confirmed
   54b7d954aa02f5069bfc0fcac0b7091388ee6e08f3dc20a930683ded31d80ecb (both of its copies equal, CDFRESH_N41_STAGE).
8. FILLED (D-1284): G2 does not run; the single-check gate line stands ("single checks only at 35ecbe91 (840 to
   844, 546, 809 to 816, 495 to 499; 325 its known red); no full gate", plus check 339 PASS 191 of 191 at the lead
   tip for the set entry). Why: the 1.50 of row 1 leaves the plan under the 750 limit (G-0135 order), and no figure
   of this run is a claim beyond the development path; row 1 (the addendum's and D-1280's "staging and re-seal"
   machine time, this prereg's "full gate G2": the same row) is deleted from section 7's table (worst case with the
   cloud cap and the retry line: 744.66, section 7).
9. FILLED (3 Dec): two blind Opus reviews, one on rules and reporting, one on executability, over four rounds:
   FINAL-NO at the first draft, at ddf31b0a and at 1b745c70, each answered by a revision; both FINAL-OK at 64a56bd3.
   Their non-blocking points were then applied (guard-refused folder wording, MISSING_A read by no scorer, S10
   `--arms d_quote_fallback,b_b1`, a part with both arms failed). This file's SHA-256 and commit are in DECISIONS as
   "CONTRADOC_NEWSHIMMER_PREREG FINAL sha256 <hex>"; TO_FILL 6, T0, the read time and the forecast line are launch-time
   values written into DECISIONS at the launch, and change nothing above.

## Addendum A1 (2026-12-03 09:21 +0300, before any launch that ran an item and before any reply; D-1287)

The section 7 launch condition used 33.5933, the worst case of the whole queued paid plan (this run, the dev36
waves and the causal Shimmer pass). Under rule 4 (rented-machine and API spend under one 750 USD limit) that gives
711.07 + 19.04 + 33.59 = 763.70, over 750, so the first launch at 09:15 was stopped at 09:20 before any item ran
(D-1286). Two Opus checks (09:23) agreed on this narrower condition, applied to the plan that is actually launched:
this run launches alone, and the dev36 waves and the causal Shimmer pass stay held until the operator states the
750 basis or this run's spend is closed. Condition: Lambda total from the guard's ledgers at launch + API spend
since D-1164 from the spend store + every open API intent's cap + this run's worst case (2 x 3.7733 + the one
retry 3.7733 + the cloud cap 3.0 = 14.3199) + the storage line 0.50 <= 750. Reading at 2026-12-03 09:21 +0300: 711.4744 + 19.0425 +
2.0 (gen-api1-v2-c101729b5b77, open since 27 Nov) + 14.3199 + 0.50 = 747.34; no machine running. Nothing else in
this file changes; the launch commands, items, bar, scoring and read-time rules stand as written.

## Addendum A2 (2026-12-03 12:33 +0300, before the reading: S6 not run, no k1 line, no reply scored; D-1295)

Role B's third scoring session (R3, 12:28 to 12:30) ran S1 to S5 with exit 0 (faults 0; 14 B3 arm-items selected) and
stopped before S6 on its own judgment because S5 printed "B3 runs 0": the pinned `n41_inputs.py` (5ccb378e) passes
`<run>\results\evidence\<bundle>\B3` to `miss_diagnosis.resolve_run`, which accepts a run folder (logs\agent_bus.jsonl
or audit\), while the light path keeps each B3 run in that folder's `run` subfolder. Nothing was read: S6, the look of
the reading, did not run, and no figure exists and no reply was scored; S5 did write the gold map (GOLD_N41.json,
CLASSES_N41.json) into role B's old WORK folder, labels only, joined to no reply and not opened by the lead.
Two earlier sessions stopped at S2 on command form
(D-1088 notes of 12:21 and 12:28).

Change (S5 only, two edits, nothing else): `n41_inputs.py` passes `B3\run` when that folder exists (else `B3` as
before), and after the loop stops with "STOP: B3 runs resolved n of m selected" when the resolved count is not the
number of selected B3 arm-items. New SHA-256 f84bc2e759e4a09d87642a91577ce294dd8467298ee3dac9bb31c2362006cae1 (was
5ccb378e). Proof by the lead on its own copies of the two runs (light-20261203T092129 and T092316, folder names and
existence only, miss_diagnosis at afe646b6 equal to the checkout): 14 B3 folders, resolved 0 with the old path, 14 with
the new.

Restart: a new WORK folder `B\cdfresh_n41_score_r4` (the old WORK keeps what S5 wrote, untouched); role B copies its
four checked S2 inputs (rows_capture.py 54b7d954, KEYS_N41.json, BUNDLE_TO_ID.json, TIERS_N41.json) into it by
literal-path copies, runs S2's check, S3 and S4 again as written (S2 checks the placed tool set, the old n41_inputs.py
included), then runs S5 with the fixed `n41_inputs.py` from the new IN folder after its SHA-256 is checked, and goes on
S6 to S12 as written. The read time 12:12, the items, the arms, the bar, the scorers and every other script stand.

A2 continued (2026-12-03 12:37 +0300, before S6, after two Opus checks of A2: check A GO, check B NO-GO on the count of re-placements).
Outcome words: section 5 point 1 allows one re-placement for a mechanical fault after role B's read STOPs. Role B's
read has stopped three times (R1 and R2 at S2 on command form, R3 before S6 on the S5 layout), so the one allowed
re-placement (R2) is spent and section 5 point 1 applies: every one of the three paired comparisons gets the outcome
word "not a reading", decided now, before any figure. R4 still runs, as a mechanical completion of the scoring, so the
figures are computed and shown with that word (section 5 point 1: "figures still shown"); S9 passes
`--not-a-reading "role B's read stopped three times on mechanical faults (two command-form stops at S2, one S5 run-layout
stop); the one re-placement of section 5 point 1 is spent (A2, D-1296)"`. No figure of this run supports a claim; the
report says so beside every figure. If R4 STOPs again (including the new S5 layout STOP), that STOP is the result and no
further re-placement is made under this prereg; a later reading needs its own dated decision. The rest of A2 stands.

## Addendum A3 (2026-12-03 13:00 +0300, operator decision, before any figure; G-20261203-1259, D-1298)

Operator decision, made before any result was seen (Seckin 12:58, relayed G-20261203-1259): "puanlamalardaki duruşlar
yüzünden resmî sonuç sayılmayacak diye bir şey yok. Puanlamaları duruş olmayacak şekilde tekrar yap, baştan başla.
Resmî sonuç sayılacak." The "not a reading" word of A2 continued (D-1296) and the "no further session" of D-1297 are
lifted by this decision. At the time of this addendum no figure of this scoring exists: R1 to R4 stopped before S6,
and the R5 session (started 12:56) has handed nothing back.

The scoring is done from the start (S2 onward, on the saved run outputs; no new run), in one session whose every
command is written out, and its result is the official reading with the measures and outcome words of section 5.
R5 is that session (it reruns S2 to S12 from its inputs, with every command written); its S9 was told to pass
`--not-a-reading`, which by this decision no longer applies: if R5 completes, S9 alone is run once more, by one
written command, without `--not-a-reading` and into a new output file (N41_PAIRED_OFFICIAL.json), on the same rows
files; cd_fresh_paired.py is deterministic on its inputs, so the figures are the same and only the outcome words are
added. If R5 stops, the scoring starts again from S2 in a new folder as one pinned runner script that the lead has
run end to end on a dry copy first (G-20261203-1301), with no outcome word removed for the stop.
