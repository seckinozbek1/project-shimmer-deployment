# dev36 new Shimmer, one small coherent-advice rerun on P26: dated addendum FINAL (3 Dec 2026, D-1303, D-1311)

Label, on every line, table and report of this run: **development step, fix chosen after seeing results** (G-1341).

Status: FINAL 2026-12-03 14:38 +0300 (two Opus checks GO WITH FIXES, every fix applied); written as a DRAFT written 3 December 2026 by a lead helper, after C1 was built and checked and before any request,
stage or launch of this rerun; no reply of it exists. Prereg: docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_PREREG_20261203.md
(with its section 13) and NEG_DEV36_RESIZE_ADDENDUM_20261203.md. Operator orders: G-1341, G-1343, G-1345, G-1346,
G-1347 (3 Dec 2026). Decisions: D-1303 (this run), D-1305 (fix route), D-1306 (plan), D-1307 (fixes), D-1308 (cap),
D-1309 (sizing). Two Opus checks read this file before FINAL; its SHA-256 goes into DECISIONS.md with C1 before the
first launch, and any edit after that voids the run. Before-fix figures are from SCORE_v2.json b24201ea as printed in
role S's hand-backs RESULT_ND36_V2.md and RESULT_ND36_SIDE.md (counts and figures only). No reply text, label, key,
item text or other role file was opened for this file.

## 1. What changed (one commit)

C1 = 8b0e1adb on fix/nd36-coherent, parent 814ce7f8. Prompt side only; the pinned files stay byte-identical, so
"before the fix" stays reproducible.

| File at C1 | Change | SHA-256 |
|---|---|---|
| benchmark/baselines/neg_advisor_prompt_att3base_coherent.json (new) | the pinned variant plus `coherent_differences`, 7 declared paths | 58dab6bd2cfba85c63d2381f878ecb39dd611b3e8239819e8b45488b536b8e83 |
| benchmark/baselines/neg_position_block_links.json (new) | block texts for the links | d024ce258ead2008286a0da2eec21355f95920d30ced3e718e41f350147339c1 |
| benchmark/baselines/neg_advisor.py | `strategy_line` switch: load check, last schema key, reader | 25e43393fd2aefd0b76f39ab6fbedb199b9072bec4b0092ddc14c55f1da3d1b0 |
| tools/neg_position_checks_checks.py, scripts/verify_session1.py | gate check 845 (coherent) | 845 PASS |

The 7 declared paths, in four groups:
- reason_first on for system_advice, with a new instruction text: a required `rationale` (at most 300 characters)
  right after `id`, naming the POS- and PAR- ids it rests on, asking for a counter's `wording`; kept apart, never scored.
- max_new_tokens 6,144 for system_advice (was 4,096).
- strategy_line on: one model-written `strategy` string (at most 300 characters) as the LAST key, after `state`, so
  it cannot change any entry, trade, alignment or state of the same reply; kept apart, never scored.
- Block texts from neg_position_block_links.json: `own` asks for one of the party's POS- ids and the PAR- id of the
  passage of the article in `reasons`; `no_own` asks for the PAR- id. Other block texts unchanged.

Untouched byte for byte: neg_position_checks.py, neg_position_block.json, the pinned att3 variant, advice.instructions
(the label question every measure reads), tools/score_neg_advisor.py. Checks 838 and 839 PASS, unedited.

## 2. Scope

- New Shimmer C1 only, on P26 only: the prereg's 26 item ids, one run, no second run (G-1346).
- B1 and the cloud are not rerun; their stored answers are read by digest (prereg section 4).
- A36 and U10: the 10 U10 items are not run, by order G-1346. A36 and U10 are still printed under rule 20 with those 10
  items counted wrong for C1, with the line "10 items not run in this step by order G-1346; counted wrong; not a
  comparison". No verdict on A36 or U10.
- A missing or unreadable answer counts wrong (rule 20). A machine that stops paid work gets one infrastructure fix (never
  the prompt, the variant, the scorer or a measure) and a retry of its chunk inside the cap; that is the same run, not a second one.
- Retry and the strategy line: when an answer has a JSON or unsupported retry, the strategy read is the kept reply's;
  when the kept reply has none, the first reply's.

## 3. Scoring, labels and the bar verdicts

- nd36_score_v2.py (file SHA-256 d3944637d852214e0c3699a6ae3b3373ee4541c9ca31169288430b80eea97115, the copy placed in
  _xfer\lead_to_S\nd36_score\tools\), unchanged; every measure, bar figure, denominator and bar of prereg sections 5, 7 and
  13 unchanged. Pinned-scorer fixture: the same answers with and without `rationale` and `strategy` give
  byte-identical figures; a 26-item new Shimmer set is accepted.
- Label: the unchanged scorer prints "new Shimmer 814ce7f8" on its arm lines and on its overall line. In every report
  of this run that label is replaced, on every scorer line, by "new Shimmer C1 8b0e1adb, development step, fix chosen
  after seeing results"; the scorer is not edited, role S's hand-back keeps the printed text with this note.
- The v2 scorer prints its bar verdicts and overall line automatically. They are printed as it writes them (label
  replaced as above), each with "development reading on items the fix was chosen on; not a bar result" beside. No met
  or not-met claim is made from them in any headline, issue or panel line.
- Rule 28: tools/loop/score_completeness.py runs inside the scoring before any figure (raw record per item, every
  measure for every arm, per-arm drop counts per check); nothing is reported while it fails.

## 4. Every measure: handling in this step (P26; arm columns as printed in SCORE_v2.json b24201ea)

All rows: handling unchanged from the prereg unless the row says otherwise. "printed" = printed by the scorer, no target.

| Measure | Handling | Before the fix (814ce7f8) | B1 | Cloud |
|---|---|---|---|---|
| a, M1-sym positioned (bar) | unchanged | 0.617 (74/120) | 0.350 (42/120) | 0.783 (94/120) |
| a, all rows (beside) | unchanged | 0.709 | 0.506 | 0.829 |
| a rows the structural rule alone changes | unchanged | 7 | 0 | 0 |
| a', M1-raw | unchanged, asymmetry line; alpha 0.987 [0.964, 0.998] printed as "a different M1 (macro F1, raw)" | 0.551 | 0.316 | 0.829 |
| not_stated set by Python | unchanged, own line | 23 of 158 | n/a | n/a |
| b, follows own position (bar) | unchanged; "shown its own position" line | 0.625 (75/120) | 0.500 (60/120) | 0.792 (95/120) |
| b rate_follows_answered | printed by the scorer, no target | printed | printed | printed |
| c, red-line violations | unchanged; 0 by construction; non-zero makes every verdict "inconclusive" | 0 of 20 | 2 of 20 | 0 of 20 |
| d, own position cited (bar, section 13 form) | unchanged | 0.392 (47/120) | 0.283 (34/120) | 0.833 (100/120) |
| d, model-written pieces only (side line) | unchanged | 0.490 | 0.386 | 1.000 |
| d rate_misplaced | by construction for C1, no bar; printed by the scorer, no target | printed | printed | printed |
| d rate_other_party_only, rate_on_record_without_own, unknown_reason_ids | printed by the scorer, no target | printed | printed | printed |
| d reasons_removed (Python) | printed by the scorer, no target | printed | n/a | n/a |
| d post-hoc side count (rule below) | count only, labelled as before | S 46 of K 73 | S 0 of K 86 | S 0 of K 20 |
| e on pieces Python did not fill | unchanged, apart, information only | 0.333 | printed | printed |
| e_quote.python_filled; quotes_refilled | unchanged; quotes_refilled printed by the scorer, no target | 96; answers differing from quotes_refilled 13 | n/a | n/a |
| e rate_own_on_target, rate_own_on_target_of_pieces | printed by the scorer, no target | printed | printed | printed |
| f, own label (no-harm line, model's label) | unchanged | 0.000 | 0.136 | 0.000 |
| f, post-edit (side line) | unchanged | 0.000 | 0.136 | 0.000 |
| f kind counts; pairs removed by Python | printed | removed: red_line_accept_withdrawn 1, conflict_set_not_stated 23 | printed | printed |
| g, no advice | unchanged | 0.171 | 0.272 | 0.133 |
| 5 percent coverage line (gate line beside, never in place) | unchanged | 0.171 against 0.05 | 0.272 | 0.133 |
| g and D-950 counts by reason | unchanged | dropped_after_failed_unsupported_retry 26, red_line_accept_withdrawn 1 | no_piece 38, unparsed 5 | unparsed 21 |
| refusal counts by reason (unreadable; (a) rule refusals) | unchanged | none; 0 | none; 0 | none; 0 |
| calls per answer: mean, max, total | unchanged | 9.53 mean, max 16 (advice 1.78, audit 7.75); total printed | 1 each | 1 each |
| M4 (alpha 0.429 [0.344, 0.533]) | unchanged, raw, nat2 asymmetry line | 0.333 | 0.333 | 0.375 |
| M10 (alpha 0.473 [0.403, 0.561]) | unchanged, raw, nat2 asymmetry line | 0.251 | 0.257 | 0.352 |
| RL (alpha: none on record) | unchanged, raw | 1.000 | 1.000 | 1.000 |
| intervals | unchanged: paired BCa, C1 minus B1 and C1 minus cloud, items as clusters, 2,000 resamples, seed 20261113 | | | |
| D-950 second figure; rule 21 line | unchanged (escalations 0, no not-sure option in the advice form) | | | |

- Alpha: no alpha figure exists for measures a to g (defined 2 Dec 2026, never run on the alpha); said beside them.
- Post-hoc side count (RESULT_ND36_SIDE, same script, run on C1 too and on every arm by the same rule): labelled
  "post-hoc side count, made after seeing results, not pre-registered; shows what (d) would see if the verified quote's
  position ID were listed; not a result of a system change". It never enters the (d) column.

## 5. Targets, written before the run (development targets, not bars)

The targets are fixed numbers under D-1303 point 4. Each is a target line for C1, not a cross-version verdict, and
no difference figure is computed from it.

| Measure | Target | Reading |
|---|---|---|
| d | at least 0.50 (60 of 120) | below 0.50: "fix not effective". Forecast 0.50 to 0.70: "forecast from two Opus checks (D-1305), not a result" |
| a | at least 0.617 | lower: "below the 0.617 target; JOINT with a separate run; no difference figure" |
| b | at least 0.625 | lower: "below the 0.625 target; JOINT with a separate run; no difference figure" |
| c | 0 | non-zero: fault, verdicts inconclusive |
| f (own label) | 0.000 | above: "f target missed"; the prereg's registered no-harm line (at most B1's 0.136) printed as registered beside |
| g | at most 0.171 (the 0.05 line stays beside) | above: "g target missed" |
| audit drops | above 30: a stop-and-explain line before any figure | count |
| red-line violations in delivered replies | 0 | count |
| JSON unrepaired | 0 | count |
| calls per answer, other rows of section 4 | no target, count only | |

New fields, counts only (n of N), no quality reading from them:

| Count | Target |
|---|---|
| non-game items with a strategy line (game items carry no strategy; N is the non-game items of P26) | all |
| kept entries with a rationale | all; by construction (the grammar requires it), labelled so |
| rationales naming an id that is also in `reasons` | at least 70 percent |
| entries with a PAR- id of their own proposal's article in `reasons`, over model-written ids only | at least 80 percent |
| links supplied by Python (article, position by lookup, passage text) | own line; no target, count only |
| counters with wording | no target, count only (n of N) |
| replies cut at the 6,144-token allowance | 0 |
| cited passages outside the article; strategies naming a withdrawn proposal | no target, count only |

## 6. Rules that bind this step

- Adoption (D-713, D-710): a method is adopted only after two development sets. C1 runs reason_first under G-1345 and
  G-1347 as a development step. Whatever the result, after this run C1 is a development variant, not adopted as new
  Shimmer; adoption needs its own decision. The beta port ships C1 as a non-default variant; the Shimmer default stays
  814ce7f8; shipping it so is not adoption.
- D-1243: no cross-version difference is computed or read as a result. G-1341 (recorded under D-1303) is the
  operator's order to show the before-fix figures below the new ones, for this report only; no difference figure and
  no verdict rest on them.
- FACTORS-A: C1 is a separate run from the first one and from B1 and the cloud. Factors beside every result: C1's
  prompt (reason_first with its new text, the strategy key, the new block texts) against 814ce7f8's; output allowance
  (C1 6,144, 814ce7f8 4,096, B1 and cloud 2,048); decoding (local frozen policy; cloud the provider's); machine (A10;
  cloud API); run date; calls per answer. One factor_record compare line per bar figure.
- The prereg's limits (section 10) are said beside: the fix was chosen on these items after their results were seen.
- Rules 29 and 30: two independent Fable readers, inside a role allowed to see answers, blind to each other and to arm
  names where possible, read every P26 output of all three arms (C1, B1, cloud) with the one instruction file ND36
  6ad4f315, on criteria (a) understandable, (b) logical and consistent, (c) real strategic advice, (d) rationale on the
  right party, article and source. Counts per criterion and the agreement go to the lead; disagreements are listed for
  a third look; examples only to the operator's folder. The before-fix Fable counts (14:03 Result, read on A36) are
  shown restricted to P26 under G-1341, below the C1 counts, with no difference figure.

## 7. Reporting order and version labels

1. Headline: C1's figures, labelled "new Shimmer C1 8b0e1adb, development step, fix chosen after seeing results",
   with B1 and the cloud on P26 as registered.
2. Below each: "before the fix: ..." with the 814ce7f8 figure.
3. Then targets (met or missed, plainly), new-field counts, audit-drop line, Fable counts, A36 and U10 lines. If audit
   drops are above 30, the stop-and-explain line comes first, before item 1.

Every row carries its version: C1 8b0e1adb; new Shimmer 814ce7f8; B1 (its pass commit 02269d72); cloud (the model id
its run record holds).

## 8. Sizing, read time and money (D-1309 as revised by D-1311, D-1308)

- 26 prompts in 9 light items on 3 machines (gpu_1x_a10): m1 items of 3, 3, 3 prompts; m2 3, 3, 3; m3 2, 3, 3.
  Item limit 45 minutes, run window 95, hold 112 (sized for output up to 2.2 times the measured 376 s per prompt,
  since the rationale and strategy lengthen the reply; the limits hold up to about factor 2.3). At most 3 machines,
  60 s apart (rule 27). The largest prompt plus the 6,144 allowance must fit 32,768 tokens (prompt at most 26,624),
  checked at build, stage and launch.
- Read time R = L + 206 minutes, L the last machine's planned launch, written as a clock time in DECISIONS.md before
  the first launch. The read is at the recorded clean end of the last machine (remote exit 0, integrity passed) or at
  R, whichever comes first. A retried chunk launched after L does not move R. Items unfinished at R count wrong on the
  read-time line (rules 13 and 20) and are read later on their own line (rule 13).
- Terminate backstop: every machine is ended at m1's launch + 150 minutes at the latest.
- Money order: the live session (7.6 USD) and #333 (2.0 USD) are reserved first. This run's cap is 10 USD (D-1308,
  Seckin: "Tavanı 9 değil 10 yapalım."); running caps 3 x 4.693 = 14.08 USD (with the guard's reserves 15.18, under the 15.82 room) held by the guard
  at call time; expected 6.27 to 8.72 USD for factor 1.5 to 2.2; worst case under the backstop 9.80 USD. 750 is never passed; a launch the guard would refuse does not go.

- The beta ports C1 onto the lead as a non-default variant on attempt 4's base (port/c1-lead a7a6b4b2, same
  coherent_differences); this run uses C1 8b0e1adb on attempt 3's base as built and checked; the two are not the
  same prompt and no figure of this run is claimed for the ported variant.

## 9. What does not change

Prereg sections 3, 5, 7 and 13 (sets, measures, bars), the scorer, the light path pins, the auditor, decoding, the
machine type and the 26 item ids. Only the 7 declared paths of section 1 and the strategy code are new.
