# dev36 new Shimmer, the second small coherent-advice rerun (C2) on P26: dated addendum FINAL (3 Dec 2026, D-1326, D-1327, D-1334, D-1335)

Label, on every line, table and report of this run: **development step, fix chosen after seeing results**.

Status: FINAL 2026-12-03 18:36 +0300, written by a lead helper before any C2 request was answered, stage or launch; no C2 reply exists.
Adapted from the C1 addendum (NEG_DEV36_COHERENT_ADDENDUM_20261203.md, FINAL); only what C2 changes is changed. Prereg:
docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_PREREG_20261203.md (with its section 13) and
NEG_DEV36_RESIZE_ADDENDUM_20261203.md. Decisions: D-1326 (the dev36 fix route: one Fable plan and two Opus checks, both
GO WITH FIXES, every fix applied), D-1327 (5 machines, ceiling 755), D-1334 and D-1335 (operator orders G-20261203-1829
and G-20261203-1830: a conditional attempt-4 confirmation, run only if C2 passes; if C2 fails, the dev36 retry is the
operator's decision). This file's SHA-256 goes into DECISIONS.md with C2's two digests before the first launch, and any
edit after that voids the run. Before-fix figures are from SCORE_v2.json b24201ea as printed in role S's hand-backs
RESULT_ND36_V2.md and RESULT_ND36_SIDE.md (counts and figures only). No reply text, label, key, item text or other role
file was opened for this file.

## 1. What changed (one commit)

C2 = ce57a0e1d8b229113a25f340c08db8f779a8d90a on fix/nd36-coherent2, parent 0c727080, whose parent is C1's 8b0e1adb.
Prompt side only; no code change. C1's files, check 845 and the pinned files stay byte-identical, so "before the fix"
and C1 both stay reproducible.

| File at C2 | Change | SHA-256 |
|---|---|---|
| benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json (new) | C1's coherent file with exactly two values changed | 9802a7ef731707172b41e4d43fb708c9787f67913f444f8e1b924d8047db8b9b (config digest 7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980) |
| tools/neg_position_checks_checks.py, scripts/verify_session1.py | gate group coherent2, check 847 | 847 PASS |
| CLAUDE.md, docs/CLAUDE_REFERENCE.md | NEG-COHERENT-B line and its reference text | n/a |

The two changed values (`git diff 8b0e1adb ce57a0e1`):
- `advice.methods.reason_first.instructions_extra` (1,269 characters, against C1's 603): a `rationale` right after `id`
  and a `strategy` after `state`, each within 300 characters; the stance chosen from the party's latest own position
  (listed first; a RED LINE that applies decides over it): accept when it supports the proposal as written, counter when
  it accepts only with a change, reject when it objects to the whole, never a counter against a supported proposal;
  `reasons` holds one own POS- id and the PAR- id of the passage of its article, never another party's position or
  another proposal; a counter's `wording` is the proposal's own text changed only where the own position asks, moved
  toward it as a middle ground, never a copy and never away from it; a rule for a proposal with no own position (rest on
  the passage, other parties may be named, never treated as one's own, accept unless a reason to counter); a strategy
  that holds the RED LINEs and at most two other holds, gives one thing matching the trades, names whom to approach.
- `coherent_note`: the C2 note (D-1326, the C1 cause plan section 3, the two Opus checks' fixes).

Unchanged from C1, byte for byte: the block file neg_position_block_links.json, the method (reason_first), the schema,
the system_advice allowance (6,144), strategy_line on, `coherent_differences` (the same seven paths against the pinned
attempt 3 variant), advice.instructions (the label question every measure reads), neg_advisor.py,
neg_position_checks.py, neg_position_block.json, tools/score_neg_advisor.py. Checks 838, 839 and 845 PASS, unedited.

## 2. Scope

- New Shimmer C2 only, on P26 only: the same 26 item ids as C1 (digest
  b90b9ba31d3bae48df789fa78d394f39888f1801015add56210737501022dbe5), one run, no second run.
- B1 and the cloud are not rerun; their stored answers are read by digest (prereg section 4).
- A36 and U10: the 10 U10 items are not run, as for C1 (G-1346). A36 and U10 are still printed under rule 20 with those
  10 items counted wrong for C2, with the line "10 items not run in this step by order G-1346; counted wrong; not a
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
  of this run that label is replaced, on every scorer line, by "new Shimmer C2 ce57a0e1, development step, fix chosen
  after seeing results"; the scorer is not edited, role S's hand-back keeps the printed text with this note.
- The v2 scorer prints its bar verdicts and overall line automatically. They are printed as it writes them (label
  replaced as above), each with "development reading on items the fix was chosen on; not a bar result" beside. No met
  or not-met claim is made from them in any headline, issue or panel line.
- Rule 28: tools/loop/score_completeness.py runs inside the scoring before any figure (raw record per item, every
  measure for every arm, per-arm drop counts per check); nothing is reported while it fails.

## 4. Every measure: handling in this step (P26; arm columns as printed in SCORE_v2.json b24201ea)

All rows: handling unchanged from the prereg unless the row says otherwise. "printed" = printed by the scorer, no target.
C1's own P26 figures are shown beside as printed in its scored hand-back, never typed in; no difference figure is
computed from them.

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
| d rate_misplaced | by construction for C2, no bar; printed by the scorer, no target | printed | printed | printed |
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
| intervals | unchanged: paired BCa, C2 minus B1 and C2 minus cloud, items as clusters, 2,000 resamples, seed 20261113 | | | |
| D-950 second figure; rule 21 line | unchanged (escalations 0, no not-sure option in the advice form) | | | |

- Alpha: no alpha figure exists for measures a to g (defined 2 Dec 2026, never run on the alpha); said beside them.
- Post-hoc side count (RESULT_ND36_SIDE, same script, run on C2 too and on every arm by the same rule): labelled
  "post-hoc side count, made after seeing results, not pre-registered; shows what (d) would see if the verified quote's
  position ID were listed; not a result of a system change". It never enters the (d) column.

## 5. The pass line, written before any C2 output

The success line is docs/loop/stages/ND36_C2_PASS_LINE_20261203.md (commit d5c97bad, SHA-256
d7a3fcaa61cc639a0b3e64085b8d48234de43a1a69d454456f48744f23957903), written by the lead at 18:31 before any C2 output
existed. Its lines, and only its lines, decide whether C2 has passed; this addendum restates none of its numbers as its
own and adds no target that could override it. In short: five reader lines (yes counts of 26 on criteria a to e), the
P26 scorer lines for (d), (a) and (b), two Python count lines (delivered stances against the entry's own latest position
no more than C1's; rationales or strategy lines cut at the 300-character cap in no more than 2 of 26 items) and the run
integrity line under rule 20. Any line failed means C2 has not passed.

- C1 is read again in the same reader pass to measure reader drift, as the pass line says; when C1's re-read counts move
  by more than 3 on any criterion, the pass line is read against the re-read counts and both readings are shown.
- If C2 passes: the attempt-4 confirmation of D-1334 may follow, under its own decision. If C2 fails: no attempt-4
  confirmation; whether to try dev36 again goes to the operator as a SORU (D-1335).

The C1 development targets (section 5 of the C1 addendum) are printed beside, met or missed plainly, as information
only; they decide nothing for C2. New fields, counts only (n of N), no quality reading from them:

| Count | Target |
|---|---|
| non-game items with a strategy line (game items carry no strategy; N is the non-game items of P26) | all |
| kept entries with a rationale | all; by construction (the grammar requires it), labelled so |
| rationales naming an id that is also in `reasons` | at least 70 percent |
| entries with a PAR- id of their own proposal's article in `reasons`, over model-written ids only | at least 80 percent |
| links supplied by Python (article, position by lookup, passage text) | own line; no target, count only |
| counters with wording | no target, count only (n of N) |
| rationales and strategy lines over 300 characters | count only here; the pass line's line 7 decides |
| delivered stances against the entry's own latest position | count only here; the pass line's line 7 decides |
| replies cut at the 6,144-token allowance | 0 |
| cited passages outside the article; strategies naming a withdrawn proposal | no target, count only |
| audit drops | above 30: a stop-and-explain line before any figure |

## 6. Rules that bind this step

- Adoption (D-713, D-710): a method is adopted only after two development sets. C2 runs reason_first as a development
  step. Whatever the result, after this run C2 is a development variant, not adopted as new Shimmer; adoption needs its
  own decision. The Shimmer default stays 814ce7f8; a pass of C2 only opens the conditional attempt-4 confirmation
  (D-1334).
- D-1243: no cross-version difference is computed or read as a result. The before-fix and C1 figures are shown below
  the C2 ones for this report only, under the same order as for C1; no difference figure and no verdict rest on them.
- FACTORS-A: C2 is a separate run from the first one, from C1 and from B1 and the cloud. Factors beside every result:
  C2's prompt (the C2 reason_first text) against C1's and 814ce7f8's; output allowance (C2 and C1 6,144, 814ce7f8
  4,096, B1 and cloud 2,048); decoding (local frozen policy; cloud the provider's); machine (A10; cloud API); run date;
  calls per answer. One factor_record compare line per bar figure.
- The prereg's limits (section 10) are said beside: the fix was chosen on these items after their results were seen, and
  the C2 text was written after the C1 results on the same 26 items were read. It is never a confirmatory result.
- Rules 29 and 30: three blind readers (the pass line's reading section), inside a role allowed to see answers, blind to
  each other and to arm names, with arm labels hidden and the order shuffled, read every P26 output of C2 and C1 (and of
  B1 and the cloud as for C1) with the same rule 30 criteria text (a) to (e) and the same per-item rule for combining the
  three readers as for the C1 counts. Counts per criterion and the agreement go to the lead; disagreements are listed
  for the third look, as for C1; examples only to the operator's folder.

## 7. Reporting order and version labels

1. Headline: the pass line's verdict (passed or not passed, every line with its count), then C2's figures, labelled
   "new Shimmer C2 ce57a0e1, development step, fix chosen after seeing results", with B1 and the cloud on P26 as
   registered.
2. Below each: "C1: ..." with the C1 8b0e1adb figure and "before the fix: ..." with the 814ce7f8 figure.
3. Then the C1 re-read drift line, new-field counts, audit-drop line, reader counts, A36 and U10 lines. If audit drops
   are above 30, the stop-and-explain line comes first, before item 1.

Every row carries its version: C2 ce57a0e1; C1 8b0e1adb; new Shimmer 814ce7f8; B1 (its pass commit 02269d72); cloud
(the model id its run record holds).

## 8. Sizing, read time and money (D-1327; docs/loop/stages/drafts/nd36_c2/LAUNCH_STEPS.md and the plan printout)

- Rule 32 smoke first: 1 light item of 2 prompts on 1 machine; the nd36c2_smoke.py gate must print PASS for the same
  commit (SMOKE_GATE.json, C2) before any wave machine is launched. A failed gate stops the launch.
- Then 26 prompts in 10 light items on 5 machines (gpu_1x_a10), item sizes 3,3,2,3,2,3,2,3,2,3 in order, machines of
  6, 5, 5, 5 and 5 prompts. At most 3 machines per wave, 60 s apart (rule 27). The largest prompt plus the 6,144
  allowance must fit 32,768 tokens (prompt at most 26,624), checked at build, stage and launch. Holds, item limits and
  run windows are the plan's printout (PLAN.json), never typed in.
- Read: at the recorded clean end of the last machine (remote exit 0, integrity passed) or at the backstop, whichever
  comes first. A retried chunk does not move the read. Items unfinished at the read count wrong on the read-time line
  (rules 13 and 20) and are read later on their own line (rule 13).
- Terminate backstop: every machine is ended 94 minutes after the first launch at the latest, written as a clock time in
  WAVE.json and DECISIONS.md.
- Money: room = ceiling 755 - spend 733.14 - live-session reserve 7.60 - the guard's 1.00 margin = 13.26 USD. The wave
  peak (running caps plus the guard's reserves) of 10.93 fits. Expected 6.91 USD for the wave plus 0.72 for the smoke;
  worst case under the caps and the backstop 8.48 plus 0.84. All figures are held by the guard at call time; if the
  spend is higher at launch, the plan is run again and a plan that does not fit the room is refused. 755 is never
  passed; a launch the guard would refuse does not go.

## 9. What does not change

Prereg sections 3, 5, 7 and 13 (sets, measures, bars), the scorer, the light path pins, the auditor, decoding, the
machine type, the 26 item ids, the block file, method, schema, allowance and strategy_line of C1. Only the two values of
section 1 are new.
