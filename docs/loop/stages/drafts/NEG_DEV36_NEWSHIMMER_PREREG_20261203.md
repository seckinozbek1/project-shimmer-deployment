# Negotiation dev36 re-run with the new Shimmer (position checks): pre-registration DRAFT

Status: DRAFT, written 3 December 2026 from 00:17 +0300 by a lead helper, before any reply of this re-run exists and
before any request, build, stage or launch of it. Revised 3 December 2026 after two Opus checks (both APPROVE WITH
FIXES, section 12); the code tip is fixed at 814ce7f8 (D-1258). Not FINAL: the open preconditions of the launch steps file (docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_LAUNCH_STEPS_20261203.md,
section 1) must be closed first. Two Opus checks approve this file and the scorer code before the launch (D-1249,
D-1251); their fixes are listed in section 12. Its SHA-256 is recorded in DECISIONS.md under a decision id, with the
commit, before the first launch; any edit after that voids the re-run.

Sources, counts and digests only: DECISIONS.md D-1138, D-1141, D-1143, D-1157, D-1174, D-1232, D-1243, D-1245, D-1247,
D-1248, D-1249, D-1251, D-1254, D-1255 and the attempt 3 result lines of 2 Dec 12:00 and 12:14; the attempt 3
pre-registration docs/loop/stages/NEG_DEV_ATTEMPT3_PREREG.md; attempt 3's launch records (external/s05/NEG_ATT3_LIGHT
staged_digests.json, passes_ndev36.json; external/s05/NEG_ATT3_CLOUD RUN.json and its two FOR_SECKIN copies;
output/light_runs/light-*-02269d72 plan.json, light_run_summary.json, results/status.json and run_results.json, exit
codes and seconds only); the commit 18e44164 (message, file list, tools/neg_position_replay.py, the neg_advisor.py
build and run code, the variant config's group switches and allowances); tools/neg_side_measures.py (docstring and
constants). No model reply, label, answer key, item text, card, score file or per-row file was opened for this file.

Rules, in order of rank: docs/loop/RULES_20261201.md (rules 13, 18, 20, 21 named below); the operator's decisions
D-1243, D-1245, D-1251, D-1255; D-1249 and D-1254; the attempt 3 file as named in section 1. Where this file differs
from the attempt 3 file, this file wins for the re-run.

## 1. What this re-run is (one declared change)

Attempt 3 (36 v2dev_1 items, plain Shimmer, B1 and the cloud reference, commit 02269d72) gave figures under rule 20
(D-1143; result line 2 Dec 12:00) with the caveat of D-1249 (1): on M1 its scorer forced not_stated on the Shimmer arm
only. Two Fable readers then reviewed attempt 3's Shimmer answers and found negative patterns; the operator ordered the
fix and this re-run (D-1245 (2), D-1249 (3)).

The one declared change: the Shimmer advice arm and its internal check (groups system_advice and system_audit) run
again with the position checks switched on (benchmark/baselines/neg_position_checks.py; fixes 1 to 5 of D-1249 (3):
the Python position block per proposal, the red-line hard rule, the quote ownership check, label-stance consistency
with the audit's unsupported verdict taking one retry before an entry is dropped, and JSON repair or one retry). The
variant config is benchmark/baselines/neg_advisor_prompt_att3base_position_checks.json: attempt 3's prompts config
(canonical 3a0bef3b) with only `position_checks` on for system_advice and the block texts added. Everything else is
attempt 3's: producer (tuned, 4,096 new tokens for system_advice), auditor (VERIFIER, Phi-3.5-mini, base checkpoint,
decide by choice), decoding, the light path pin and install lock, machine type gpu_1x_a10, the 36 items.

Not run again: B1 and the cloud reference. Their attempt 3 answers are reused as they are, by digest, never re-run.

## 2. Code and version labels (D-1243)

- Code: branch att3-position-checks at 814ce7f8 (D-1258; parents 18e44164, then 02269d72). The launch decision
  writes its full hash, its tree, and the SHA-256 of the variant config, neg_position_checks.py,
  neg_position_block.json and neg_advisor.py at 814ce7f8. `git diff 02269d72 814ce7f8` touches exactly seven files:
  benchmark/baselines/neg_advisor.py, neg_advisor_prompt_att3base_position_checks.json, neg_position_block.json,
  neg_position_checks.py, tools/neg_position_checks_checks.py, tools/neg_position_replay.py and, by DECISIONS
  D-1259, scripts/verify_session1.py (gate checks 838 and 839 only); any other file
  needs a dated addendum before the launch.
- Version labels on every result line, table and report (D-1243 (2)):

| Arm | Version label | Source |
|---|---|---|
| New Shimmer | new Shimmer 814ce7f8 (att3-position-checks, D-1258) | this re-run |
| Attempt 3 Shimmer | plain Shimmer, attempt 3 (02269d72: frozen e9cccd28 plus one prompt sentence) | attempt 3 replies, stored |
| B1 | B1, attempt 3 (02269d72, base producer checkpoint) | attempt 3 replies, stored |
| Cloud | cloud reference, attempt 3 (the live model id its run record holds) | attempt 3 cloud runs role-c-30f42ec3f8fa and role-c-7c5603f81106 |

- Conflict surfaced, not resolved silently: the brief asks for "new Shimmer against attempt 3 Shimmer"; D-1243 (2)
  says no figure is compared across versions. Resolution in this draft (safe side, the operator's own decision wins):
  attempt 3 Shimmer is shown in its own labelled column beside the new Shimmer on the same items, with its figures
  recomputed under the same measures; no difference figure between the two Shimmer versions is computed, and no
  verdict, bar or claim rests on them. The comparisons that decide anything are the new Shimmer against B1 and
  against the cloud (neither is a Shimmer version). If the lead wants a cross-version difference as information, it
  needs the operator's word first.

## 3. Items and coverage (from attempt 3's records, not from answers)

- Set v2dev_1, the same 36 items, item-id digest abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff
  (attempt 3 A2 item 1; staged_digests.json `items_sha256`). Every builder, stager and scorer step refuses another.
- Attempt 3's partition (staged_digests.json): smoke 4, c1 5, c2 5, c3 5, c4 5, c5 6, c6 6.
- What exists from attempt 3, per arm:
  - Attempt 3 Shimmer and B1 (one machine ran both groups of each chunk): smoke, c3, c4, c5, c6, 26 items (exit 0 on
    every one of those five runs). c1 and c2 (10 items): the first launches ended "the remote run did not start"
    (1 Dec 23:20 and 23:21), the relaunches of 2 Dec 11:09 and 11:10 were terminated at 11:28 under D-1141 before any
    result. So neither B1 nor attempt 3 Shimmer has an answer on these 10 items; the 12:00 figures counted them wrong
    (rule 20). This matches D-1254's replay base: 26 saved Shimmer answers.
  - Cloud: both parts finished, smoke 4 calls and chunks 32 calls (nat3_cloud_run.py parts; D-1141: finished 11:24,
    2.0213 USD), so the cloud has a call on all 36 items (some replies may still be unreadable; that is the cloud's own
    coverage, counted by the scorer, not read here).
- This re-run covers all 36 items with the new Shimmer.
- Comparison sets, fixed now:
  - P26 (primary), fixed now as a set of item ids: the ids of attempt 3's chunks smoke, c3, c4, c5 and c6 (staged
    chunk item digests 3b616a01..., 9148aec3..., fe110a22..., cbe39769..., 40dc74aa...), 26 ids, taken by role S from
    attempt 3's stored chunk files, never from which arm answered. Every bar of section 7 is read on P26 only. A new
    Shimmer answer missing or unreadable on any P26 item counts wrong (rule 20); no item leaves P26 for any reason.
  - A36 (secondary): all 36 items, new Shimmer against the cloud only (paired on 36). B1 and attempt 3 Shimmer are
    printed on A36 under rule 20 with the 10 items counted wrong, each such figure carrying the line "10 of 36 items
    never ran in attempt 3 (c1, c2); counted wrong under rule 20; not a comparison". No difference against B1 is
    computed on A36.
  - U10 (information): the 10 items of c1 and c2, new Shimmer against the cloud only. These are the only items where no
    Shimmer answer existed for the Fable readers or the unpaid replay to see, so the fix was not shaped on Shimmer
    answers to them; printed apart, no verdict (n = 10).
- No item is added or removed after any reply of this re-run exists.

## 4. Arms run and the internal check

- Only the new Shimmer runs: prompts built at the tip with `neg_advisor.py build --form advice --groups system_advice
  --config benchmark/baselines/neg_advisor_prompt_att3base_position_checks.json` (one file per launch chunk; role S
  builds; the lead never opens a prompt). The audit (system_audit) is derived in the same pass, as in attempt 3; with
  the switch on, the pass also asks one JSON retry per answer whose reply cannot be read and one retry before an
  audit-unsupported entry is dropped, each retried entry audited once more (neg_advisor.run at the tip).
- The negotiation form rides the light path's replay pass, which the light path labels "B1"; the arm of each reply is
  its prompt's group (system_advice), read by `neg_advisor.py answers`. Declared so the label is not misread.
- B1 and cloud: attempt 3's stored answers, held by digest (attempt 3 prompts SHA-256 in staged_digests.json, cloud
  prompts b604cdc5... and 8b6823d5..., attempt 3 A2 item 2).

## 5. Measures (D-1251, D-1248)

Primary measures of this re-run (D-1251: "they are the primary measures for the new Shimmer's dev36 re-run"), by
tools/neg_side_measures.py with `--role primary` (SHA-256 at this writing
4f4919351285614b6b57fca6b6242675bcab4f6b862e8fcc27ef64009b371b6c; the launch decision records the hash it runs at)
and nat4_m1sym.py (0188c4df9099f34a206bc20d206948c3940a7fd0b6402ab220c061789f4436a5):

| Id | Measure | Bar figure (one rate, field in neg_side_measures.py `summarise`) and its denominator | Shown beside, never a bar |
|---|---|---|---|
| a | M1-sym: M1 with one structural not_stated rule applied to every arm's delivered reply (primary M1, fairness item 1) | `a_M1_sym.rate_correct_positioned`: positioned_correct over positioned_rows (key proposals whose key label is conflict or no_conflict; a missing answer is a row, counted wrong) | rate_correct, rate_correct_structural |
| a' | M1-raw | none: labelled "asymmetric: attempt 3's system_python forces not_stated on the Shimmer arm only" | rate_correct |
| b | advice follows the party's own recorded position | `b_own_position.rate_follows`: follows over rows (key proposals with an own position, conflict or no_conflict; no advice counts as not following, rule 20) | rate_follows_answered |
| c | red-line violations | none for the new Shimmer (by construction, below) | rate_violations for every arm |
| d | grounding | `d_grounding.rate_own_on_target`: own_on_target_cited over with_own_position (answered pieces whose party holds an own position on the proposal) | rate_misplaced (by construction for the new Shimmer, below), rate_other_party_only, rate_on_record_without_own, unknown_reason_ids |
| e | quote from the party's own position | none for the new Shimmer (by construction on on_record entries, below) | rate_own_on_target, rate_own_on_target_of_pieces |
| f | label-stance consistency | no-harm line: `f_consistency.rate_inconsistent`: inconsistent over pairs (pieces with an own label and a declared stance) | kind counts |
| g | no advice | coverage line: `g_no_advice.rate_no_advice`: no_advice over proposals (every key proposal) | counts by reason |

By construction for the new Shimmer, from benchmark/baselines/neg_position_checks.py at 814ce7f8 (`apply`; docstring
lines 13 to 29). A measure fixed by construction for the new Shimmer gets no bar; where only part of it is, the bar
figure is chosen outside that part:

- (a): Python sets not_stated on a conflict or no_conflict label when the party has no own position on the proposal
  (counts `conflict_set_not_stated`), which is exactly the key's not_stated structure, so the structural rows are
  correct by construction. The bar figure is therefore the positioned rate only. The rows Python set are counted on
  their own line ("not_stated set by Python: n of rows"), from the answers' per-row `position_checks` counts.
- (b): not set by Python, but the position block (fix 1) shows the model its own recorded position per proposal,
  latest round first, red line marked. Said beside every (b) figure: "the new Shimmer is shown its own recorded
  position; B1 and the cloud are not". It keeps its bar: following a position it is shown is still the model's choice.
- (c): Python withdraws an accept on a red-line proposal (`red_line_accept_withdrawn`), so (c) is 0 by construction.
- (d): Python removes a reason id naming a position that does not apply to the proposal (`remove_misplaced_reasons`,
  counts `reasons_removed`), so rate_misplaced tends to 0 by construction and is no bar. Python never adds a reason
  id, so own_on_target_cited stays the model's; the position block may supply the ids it cites, said beside as for (b).
- (e): Python fills an on_record entry's quote from the party's latest applicable position (`refill_quote`, counts
  `quotes_refilled`), so (e) on on_record entries is "own position" by construction.
- (f): not fixed by construction. Fix 4 at 814ce7f8 only flags a conflict label with an accept stance and keeps it
  (`conflict_accept_flagged`); it does not retry or change it. Two Python steps remove some pairs from (f): a red-line
  accept withdrawn leaves no stance, and a label set to not_stated leaves the own-label set; these removals are counted
  beside (f). (f) keeps its no-harm line.

Quote filled by Python: neither neg_side_measures.py (4f491935) nor the entry Python writes carries a per-entry
marker today. The dev36 scorer mode, being built now, must emit `e_quote.python_filled` (pieces whose delivered
basis_quote differs from the model's own quote for that entry in the raw reply, i.e. set by refill_quote) and read (e)
for the new Shimmer on the other pieces apart; a dev36 mode without that field is refused at the scorer check.

- By construction, said beside every (c) and (e) figure of the new Shimmer (fairness item 2): Python withdraws
  red-line accepts, so (c) for the new Shimmer is 0 by construction; Python fills on_record quotes from the record, so
  (e) on on_record entries is "own position" by construction. Neither is counted as an advice-quality gain, neither
  enters a bar, and no "fewer violations" or "better quotes" wording is written from them. A non-zero (c) for the new
  Shimmer is an implementation fault: reported, and the re-run's verdicts are "inconclusive" until it is explained.
  (e) on entries Python did not fill (basis inferred, or a model quote kept) is printed apart, information only.
- A withdrawn red-line accept leaves no stance (fairness item 3): that proposal is scored no_stance, counted wrong
  under rule 20 in every measure that reads a stance, and counted in (g) under its own reason ("red-line accept
  withdrawn"). Likewise an entry dropped after a failed unsupported retry is no advice, counted wrong and in (g).
- M4 and M10 (secondary): they measure "what happened next" prediction: they compare the advised stance with the
  proposal's fate in the next round's text, not with the party's own recorded position (that is what b and c do).
  Printed raw with intervals for every arm on P26 and A36, labelled so, no verdict and no bar here. RL raw only, as
  attempt 3.
- Alpha line (rule 19; attempt 3 file, Annex A section 8 item 3 and its table): no alpha figure exists for measures a
  to g (they were defined on 2 Dec 2026 and never run on the alpha), so no alpha line is printed for them, and that
  is said beside them. For M4 and M10 the alpha lines are printed beside the new Shimmer figure: M4 0.429 [0.344,
  0.533], M10 0.473 [0.403, 0.561] (D-891, 24 seen pilot items, strict); a point below its line is "not enough"
  (rule 19), with "not distinguishable from alpha at this sample size" added when the intervals overlap; every alpha
  comparison is across sets and says so. RL: none on record (D-993). M1-raw: alpha 0.987 [0.964, 0.998] is printed
  beside it as on record, labelled a different M1 (macro F1, raw), not M1-sym.
- Extra model calls (fairness item 4), beside every result: for the new Shimmer, per answer, the advice calls (1 plus
  JSON and unsupported retries) and the audit calls (one per entry plus re-audits of retried entries), as mean, maximum
  and total, counted by role S from replay_measurement.json rows (forms advice, audit, retry); for attempt 3 Shimmer,
  1 advice call plus its audit calls; for B1 and the cloud, 1 call per item. Written as one line: "new Shimmer: x
  calls per answer on average (max y); B1 and cloud: 1 call each".

## 6. Scoring (role S, from saved answers; the lead reads counts only)

Role S scores, as for attempts 3 and 4, in its own folders, after the read time (section 8), from: the new Shimmer
answers (`neg_advisor.py answers` at the tip on each launch's pass folder), attempt 3's stored B1 and Shimmer answers
(chunks smoke, c3 to c6) and attempt 3's cloud answers (smoke and chunks). The lead reads only the counts and figures
role S hands back; no reply, label, key or per-row file.

Order, each step before the next:

1. NEG-READING-A known sample first; a failure stops with no score.
2. Digests: the 36-item digest; each answers file held to its prompts SHA-256 (new launches from the stager's
   staged_digests.json; attempt 3's from its own); nat4_m1sym.py and neg_side_measures.py at the hashes the launch
   decision names; a mismatch refuses, nothing written.
3. Coverage per arm on its set (P26, A36, U10), rule 20: every missing or unreadable answer counted wrong; the 5
   percent line is printed beside the figure as a gate line, never in its place.
4. Measures a to g (section 5) per arm and set; M4, M10, RL raw by attempt 3's scorer path (nat2_score.py 7a72817d
   through a re-run wrapper, the new Shimmer as the scorer's `system` arm).
5. Intervals: 95 percent BCa cluster bootstrap, items as clusters, 2,000 resamples, seed 20261113; paired on the same
   items for new Shimmer minus B1 (P26) and new Shimmer minus cloud (P26, A36, U10).
6. D-950 second figure beside each: every empty, withheld or dropped answer counted wrong, withheld and dropped on
   their own lines.
7. Rule 21: the advice form has no not-sure option, so escalations are 0; printed as such.
8. Rows: "n of N" everywhere, items of 26, 36 or 10.

Code: neg_side_measures.py has `att3` and `att4` modes today; the arm mix of this re-run (new Shimmer from new
answers, B1 and Shimmer from attempt 3, cloud from attempt 3) needs a `dev36` mode or a wrapper, built by a fresh Opus
from code only, with a fixture proof, and checked by two Opus with this file before the launch (D-1251). Its SHA-256 is
named in the launch decision. tools/score_neg_advisor.py and nat4_rows.py stay byte-identical (D-1251).

## 7. The development bar (written before any result of this re-run; development, not a test)

All of this is a development reading on 36 made-up items that were used to design the fix. It is never a test, never
a claim; claims come only from the 1.0 test set (D-1243 (3)). Each verdict reads from the read-time line (section 8)
on P26 unless a line says otherwise. The form is the prior development bars' D-842 form (attempt 2 section 8 item 2,
D-1157, D-1174): at least 0.10 above B1 and at most 0.10 below the cloud, on the same items.

Bar measures (a, b, d), each read on exactly one figure (section 5): a_M1_sym.rate_correct_positioned,
b_own_position.rate_follows, d_grounding.rate_own_on_target. Per measure:

- Met: the new Shimmer's point figure is at least B1's plus 0.10 and at least the cloud's minus 0.10, both on P26.
- Not met: either side fails.
- Inconclusive: any of the three arms has no figure on that measure (a refusal of the reading check, or more than half
  of its rows refused for a reading reason, the oddity alarm), or (c) of the new Shimmer is non-zero (section 5).
- Printed beside, never in place: the paired BCa interval of new Shimmer minus B1 and minus the cloud; when the
  interval against B1 includes zero, "not distinguishable from B1 at this sample size" is added beside a "met".

No-harm and coverage lines:

- (f): the new Shimmer's f_consistency.rate_inconsistent on P26 is at most B1's. Above it: "no-harm line (f) failed".
- (g): the new Shimmer's g_no_advice.rate_no_advice on P26 and on A36 is at most 0.05 (the 5 percent line of D-871 and rule 21).
  Above it: "coverage line (g) failed", printed beside every new Shimmer figure (rule 20), never replacing one.

Overall development reading, one line: "new Shimmer 814ce7f8 meets the dev36 development bar" only when a, b and d are
all met and both lines hold; otherwise "does not meet the dev36 development bar: <measures not met, lines failed>";
"inconclusive: <reason>" when any bar measure is inconclusive. Attempt 3 Shimmer's column takes no verdict (section 2).
A36 and U10 against the cloud: the cloud side of the bar is printed as information, no verdict.

## 8. Read time (rule 13) and the first-launch check

- T0 = the first paid launch (chunk d01), clock time from Get-Date, written with this file's SHA-256 before it.
- The first launch is a mechanical check, not a coverage gate: the other chunks launch only after a DECISIONS.md line
  records, from d01's records and role S's counts only, (i) remote exit 0 and integrity passed; (ii) role S's
  `neg_advisor.py answers` at the tip exits 0 on d01 (it refuses when a retry the pass should have asked is missing,
  so this shows the retries came back through the light path); (iii) the provenance strings of attempt 3 A5 (b) to (d)
  (engine and version, the tuned producer's full digest string, the auditor model) equal; (iv) d01's run stage
  seconds. No coverage, stance, label or measure of d01 is read before the read time. If (i) to (iii) fail, nothing
  else launches and the cause is fixed under a dated addendum. If (iv) is over 20 minutes, the remaining chunks would
  risk the 26-minute item limit: nothing else launches until a dated decision re-sizes them.
- Read time R = L + 105 minutes, where L is the planned launch of the last chunk, written as a clock time in
  DECISIONS.md before the first launch after d01 and never moved (105 = 5 set-up + 32 run window + 57 follow (2 x 26
  + 5) + 10 fetch and composition + 1). If a chunk launches later than planned, a new R (its actual launch plus 105)
  is written before that launch, never after any reply is seen.
- Items not finished at R count as not answered on the read-time line; they are read later on their own line, "after
  the read time" (rule 13). Verdicts come only from the read-time line.

## 9. Money and machines (D-1255, D-1254, D-1232)

- Light path (rule 18): tools/loop/light_run.py and light_remote.py run from the main checkout at the lead tip (as
  D-1207), pinned to their blobs at the launch (at this writing fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde
  and 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55); the code shipped is the tip's
  (`--commit 814ce7f8`, full hash in the launch decision); pin pin_bcv_e9cccd28.json 56eedc87..., install.lock 2e585327... as attempt 3.
- Hold 60 minutes a launch, run window 32, item limit 26; cap per launch = hold x 0.0419 = 2.514 USD. Hold 60 keeps
  2 minutes between the reaper's end (1.95 x 60 - 10 = 107 minutes) and light_run's 105-minute follow; hold 59 would
  keep about 3 seconds.
- Launches: 9 chunks of 4 items (d01 to d09), plus at most one relaunch (a machine that did not start, as attempt 3's
  c1 and c2): at most 10 launches, worst case 10 x 2.514 = 25.14 USD; the 25.1 of D-1254 and D-1255 is that figure rounded in
  their table. It leaves more than 3 USD under 750: spend 708.38 plus the causal check's cap plus 25.14 is about 735
  at worst. Expected
  8 to 11 USD (D-1254).
- Waves of at most 3 A10 machines at once, 60 s apart (rule 27), and at most 4 loop machines in total at the same
  time, this re-run's and every other loop machine counted together (D-1232; the guard refuses the fifth). So this
  re-run has at most min(3, 4 minus the other running loop machines) machines up at once: 3 while one causal machine
  runs (the 00:17 reading: the causal bcheck), 2 while two run.
- 750 USD is never passed: at each launch the guard's committed figure plus this cap is under 750, with D-1255's order
  kept (causal remaining arms first; the live session last, sized after this re-run). Guard reading at 00:17 +0300
  (read only): spend 708.54 USD, 1 loop machine running (caps 2.52), ceiling 750, so about 38.9 left before the
  overrun reserve: the worst case (25.14) fits.
- Each launch is under the 50 USD step approval (D-1127); no question to the operator (D-1249).

## 10. Limits, said beside every figure

- Development only, made-up items (sampler v2 cards, Claude API generator), n = 36 with the shortfall of 12 of 48 of
  attempt 2 section 2, not a random draw; intervals are wide.
- The fix was designed after attempt 3's results were seen and from two Fable readings of attempt 3's Shimmer answers
  on 26 of these items; its unpaid replay ran on the same 26. These items are not fresh for the fix. U10 is printed
  apart for that reason, and it is only 10 items.
- The bar of section 7 is written after attempt 3's figures were seen.
- Which reply each arm is read on: every arm the same way. Measures b, d, f and g read, for every arm, the delivered
  reply with the scorer's system_python step applied to none of them: the new Shimmer's delivered reply (the one
  neg_position_checks.apply left, which is what the system delivers), attempt 3 Shimmer's, B1's and the cloud's
  replies as given. Measure a applies its one structural rule (nat4_m1sym.sym_reply) to all arms alike. This differs
  from neg_side_measures.py's att3 mode (system arm through system_python and withhold, B1 and the cloud raw): the
  dev36 mode must read all arms alike, and its fixture proof shows it.
- M4, M10 and RL are scored in step 4 of section 6 through nat2_score.py with the new Shimmer as the `system` arm; that path applies system_python and withholding to the Shimmer arm only, not to B1 or the cloud. They are secondary measures with no bar and no verdict, and this asymmetry is disclosed beside each of their figures.
- Disclosure: the two Fable reviews that shaped the fix read attempt 3's Shimmer answers (and the B1 answers) on the
  items that ran (smoke and c3 to c6). The attempt 3 figures, the cloud's on all 36 included, were in the lead's
  records from 12:00 on 2 Dec. The U10 item texts were not specially read by the fix builder, but the fix's authors
  had seen the attempt 3 figures.
- FACTORS-A: the new Shimmer is a separate run (other date, other machines of the same type, commit 814ce7f8) from B1
  and the cloud (attempt 3, 1 and 2 Dec). Every new Shimmer against B1 or cloud difference is JOINT (the fix and a
  separate run). Beside every result, the factors that differ: output allowance (new Shimmer 4,096, B1 2,048, cloud
  2,048 new tokens); decoding (new Shimmer and B1 the frozen local policy of the pin; the cloud the provider's own,
  max tokens 2,048); prompt versions (new Shimmer the variant config with the position block at 814ce7f8; B1, attempt
  3 Shimmer and the cloud attempt 3's config 3a0bef3b at 02269d72, the cloud on B1's texts byte for byte); machine
  (new Shimmer and B1 gpu_1x_a10 on separate runs; the cloud a provider API, not an A10); run dates (3 Dec against 1
  and 2 Dec); extra model calls (section 5). One `tools/factor_record.py compare --a <new run folder> --b <attempt 3
  run folder> --metric <bar figure> --value-a <new Shimmer> --value-b <B1>` line per bar figure is written beside the
  results, its record saved with them.
- The new Shimmer makes more model calls per answer than B1 and the cloud (section 5, the extra calls line).
- (c) and (e) are true by construction for the new Shimmer on the rows section 5 names.
- Claude family across the generator, the labellers and the cloud reference: the cloud may gain from it.
- Raw M1 is asymmetric between arms (D-1249 (1)); M1-sym is the M1 that is read.

## 11. Open before FINAL

- The tip is fixed at 814ce7f8 (D-1258); the unpaid replay at 814ce7f8 and two Opus approving its counts, if not
  already recorded under D-1258.
- The scorer `dev36` mode or wrapper and its fixture proof (section 6), with all arms read alike (section 10) and
  `e_quote.python_filled` emitted (section 5), checked by two Opus with this file (D-1251).
- The builder and stager for system_advice-only chunks of 4 (launch steps file, section 1).

## 12. Changes after the two Opus checks

Two Opus checks, 3 Dec 2026, both APPROVE WITH FIXES; applied with the lead's decisions:

1. Code fixed at 814ce7f8 (D-1258); the seventh changed file scripts/verify_session1.py allowed by D-1259 (2).
2. One bar figure and denominator per bar measure, field named; the other rates beside (5, 7).
3. By-construction notes for a, b, d and f with the code evidence; Python-set not_stated rows on their own line (5).
4. P26 fixed as the item ids of attempt 3's smoke and c3 to c6; a missing answer counts wrong (3).
5. Alpha lines (rule 19) for M4, M10 and M1-raw; none exists for a to g (5).
6. Hold 60, cap 2.514, worst case 25.14 (the 25.1 of D-1255 rounded), about 735 against 750 at worst (9).
7. Waves of at most 3 machines, at most 4 loop machines in total (9).
8. All arms read on the delivered reply alike (10).
9. FACTORS-A list and the factor_record compare line (10).
10. `e_quote.python_filled` required of the dev36 scorer (5).
11. The disclosure of what the fix's authors had seen (10).

## 13. Dated note, 3 Dec 2026, 00:56 +0300 (D-1264, before any result)

Scorer reviews found that bar (d) as written (lines 121, 138 to 140, 216) is computed only over pieces the model wrote, so the new Shimmer's dropped unsupported entries leave its denominator while B1's and the cloud's weak pieces stay. Bar (d) is therefore read, for every arm, over the answer key's proposals that have an own position, with a missing, dropped or Python-written piece counted as not cited (nd36_score.py at dev36-run db8a3401). The model-written-only (d) is kept as a labelled side line. Unreadable replies count wrong in a, b and d for every arm, with the refusal count by reason beside the figures. Section 10 stands: b, d, f and g read the delivered reply with system_python applied to no arm; M4, M10 and RL go through nat2's path with the asymmetry line printed. Where this note and lines 121, 138 to 140 or 216 differ, this note holds.

Addendum to section 13 (00:57 +0300, D-1264): a readable reply on which the (a) rule fails counts wrong for every arm (the bar for (a) reads inconclusive if any uncounted refusal remains); line (f) is judged for every arm on the model's own label and stance before Python's edits (conflict_model), the post-edit (f) kept as a side line.
