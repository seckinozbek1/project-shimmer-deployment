# Negotiation advisor development reading, attempt 2: pre-registration DRAFT

Status: DRAFT, 30 November 2026. Not final, not committed, nothing run, nothing paid. No model reply, label, answer key
or figure of attempt 1 beyond the counts recorded in DECISIONS.md was read for this file. Nothing under shimmer-roles or
benchmark/keys was read. Every open choice is listed at the end for two blind Opus agents; the lead decides none of
them alone.

Sources: attempt 1 pre-registration docs/loop/stages/NEG_DEV22_B1_CLOUD_PREREG_20261129.md ("attempt 1 file", FINAL,
SHA-256 ecc9a49b..., commit 3eb99f85); frozen rules docs/loop/stages/NEG_SCALE_AND_BAR_DATED_20261129.md ("frozen file");
docs/loop/DECISIONS.md; docs/CLAUDE_REFERENCE.md (NEG-READING-A line 1663, ANSWER-FORM-A line 1659, EMPTY-TAG-A line
1661, REASON-METHODS-A line 572); tools/neg_reading_check.py docstring.

## 1. What attempt 1 measured and why it gave no score

- Set: the 22 assembled v2dev_1 items, GEN_API7 pilot 2, GEN_API8 main 5, GEN_API9 main 15 (attempt 1 file lines 26 to
  29), 139 scored rows (line 75). Arms: B1 on a rented A10 and the cloud arm, one prompts file for both (lines 166 to
  187), one call an item.
- Result (DECISIONS.md line 10779, 30 Nov 2026 06:04): reading check PASS (14 cases), inputs at their digests. "Both
  arms 'no score' by the pre-registered D-871 coverage step: B1 48.2 percent not answered, cloud 15.8 percent not
  answered, each above 5 percent; every measure line inconclusive or not assessable; no dev bar written (SCORE.json
  2a2ac793)." Reread drop reasons recorded there: B1 alignment.basis not_declared 14, alignment.article empty 6,
  state.article empty 1 and not_declared 4, alignment.aligned not_declared 1; cloud reply no_json_object 2.
- Why no score: attempt 1 file line 232 and 237 to 240 (coverage above 5 percent: that arm gets no score; either arm
  with no score makes every measure inconclusive and writes no bar). The coverage bar is 5 percent (frozen file line
  145, D-871; attempt 1 file line 230 to 231). The oddity alarm (more than half not answered for a reading reason, "okuma
  hatasi olabilir", tools/neg_reading_check.py docstring) is a separate test; B1 at 48.2 percent is under half, so the
  record does not say it tripped.
- Already applied in attempt 1: the answers were read through tools/reread_replies.py (ANSWER-FORM-A) at scoring
  (attempt 1 file line 224, 214 of ndev22_score.py). The drop reasons above are what remained after that reading. So
  "reread with ANSWER-FORM-A" is not a new change; only new answer_form code would be.
- Nothing was changed after the reading (DECISIONS.md line 10779: "Nothing changed after reading; any next attempt is
  attempt 2 with its own pre-registration").

## 2. The rule that attempt 2 needs a new set or a declared change before any reply

- Attempt 1 file line 39: "Inconclusive is final for this reading: no item is added afterwards and no rule is
  lowered (D-1103)."
- Frozen file line 28 and 221 (fallback step 6) and 268: a redefinition or regeneration is "always a fresh draw of the
  whole set, never of selected items", recorded with seed and reason before any arm is read on that set; no partial
  regeneration of selected items.
- Frozen file line 285 to 290 (fallback step 2) allows "indicator only"; "inconclusive" is an allowed and here final
  verdict (frozen line 155).
- Stated honestly: the same 22 items with the same code, prompts and settings, run again, would be an infrastructure
  retry only (nothing declared changed). It would be a second draw of the same measurement, would not be a pre-registered
  attempt, and any figure from it could not be called attempt 2. A change that makes it attempt 2 must be one of: (a) a
  new set (a fresh draw of the whole set), or (b) a declared change of the arms' reading, prompt, method, cap or
  settings, written and hash-recorded here before any reply of attempt 2 exists, and named in the report as the factor
  (FACTORS-A: every change in a figure is attributed to a recorded factor; attempt 1 recorded generator versions
  GEN_API7, 8 and 9, line 207).
- Whether (b) on the same 22 items is allowed at all, given that attempt 1 saw their answers' counts and drop reasons
  (never the replies' content), is not decided by the rules found; it is an open question (section 9, Q1).

## 3. Candidate changes for the unanswered share

Chosen only from the counts and drop reasons already recorded (section 1). None looks at an attempt 1 reply. Cost class:
unpaid (laptop or fixture only), rented (Lambda A10, step under 5 USD, D-708), API (Claude API, own cap and approval).

| # | Change | Targets | Needs | Cost class |
|---|---|---|---|---|
| C1 | Widen the answer-form rereading: accept the forms behind the recorded drop reasons (not_declared, empty, no_json_object) in tools/answer_form.py, form only never content (ANSWER-FORM-A) | B1 rows not_declared and empty; cloud no_json_object | Code change in tools/answer_form.py and a reread_replies path, a proof on fixtures, a gate check. The runtime parsers in bound files stay as they are until a re-seal (CLAUDE_REFERENCE line 1659), so this changes scoring only. It would also change what attempt 1's saved replies score; re-reading them is NOT part of attempt 2 (see Q2) | unpaid |
| C2 | EMPTY-TAG-A: tag and list the empty answers by item id and use `--recheck` against attempt 1's listing | reporting only; no score changes (line 1661) | No code. It does not lower the unanswered share; it reports whether an item that was empty is answered now. Needs the attempt 1 empty listing (item ids only) | unpaid |
| C3 | Larger output cap: attempt 1 used at most 2,048 tokens an item (launch.py line 20 comment; attempt 1 file line 291). Raise it | a reply cut before its closing braces (a possible cause of empty and not_declared; not established, the replies were not read) | Changed prompts-file or launch setting, a new prompts digest, a re-seal of the B1 bundle (bound file change forces re-seal, CONTROLLER-BINDING), the cloud arm a new --max-tokens and cost forecast. Larger cap raises rented minutes and the cloud worst case | rented (B1), API (cloud) |
| C4 | Reason-first method (REASON-METHODS-A, line 572): rationale in a separate field, then the label decided from probabilities over the declared answer set. The negotiation advisor's own variant is `stepwise` (S0), declared on the `system_advice` group; the doc_judge `reason_first` is for the claim and pair choice questions, not for the advisor form. Which exists for the advisor form, and whether `reason_first` would have to be added there, is unchecked | B1 (the local arm) unanswered stance and alignment fields: a probability-decided label cannot fail on format | New or changed prompts config, a re-seal, a proof; it changes the question asked of the model, so G and the bar would measure a different system than attempt 1 and than the later validation arms unless every arm uses it | rented (B1); API only if the cloud arm also uses it |
| C5 | Cloud-only fix for no_json_object (2 recorded): a reply-form instruction or a retry of an unreadable reply | cloud arm | A retry would be a second paid call per failure; any retry changes the cost forecast (cap 2.00 USD, line 288 to 292) | API |
| C6 | Same prompts, new items only | all | A new set (section 4) | see section 4 |

Not proposed: lowering the 5 percent coverage bar, dropping unanswered proposals from the denominator, scoring "answered
rows only", or reading any attempt 1 reply to design a fix. Each would change the measure, not the system.

## 4. The set

What the rules say, with no decision beyond them:

- Attempt 1's set is the 22 assembled items, "not a random draw" (attempt 1 file line 325), 2 of 2, 5 of 6 and 15 of
  18 of GEN_API7, 8, 9 (line 325 to 326); positions 7 and 10 were provider-refused. "The other 26 dev cards are not
  generated now" (line 40). So 26 further v2dev_1 cards exist in plan, not as items (API cost for generation, GEN_API
  steps, own cap).
- v2val_1 is off limits for any system until the development bar is in the companion record (D-1108, attempt 1 file
  lines 15 to 19 and 188 to 189). No attempt 2 arm runs on a v2val_1 item. Since no development bar was written, that
  condition still holds.
- Frozen file line 28 and 221: regeneration is a fresh draw of the whole set. An attempt 2 set that mixes the 22 with
  new cards is a partial change, not a fresh draw of the whole set; whether that rule governs here (it governs
  regeneration for an undecidable share above 0.25) or only a card rule problem is not stated. Open (Q1).
- Options the rules neither allow nor forbid explicitly: (S-a) the same 22 items with a declared change (C1 to C5);
  (S-b) the 22 plus the 26 other dev cards, all 48 (more power; the health tests D1 to D4, the narrow test and the
  ceiling would have to be recounted free, role S, before any arm; attempt 1's health values would not carry); (S-c) a
  fresh draw of a whole new v2dev set. Generation of S-b or S-c items costs API money (GEN_API generator), is slower
  (one day per frozen file line 224 estimate), and goes through its own step records.
- Item ids, digest and prompts file for attempt 2 would be new and written here before any request; attempt 1's
  digest 0c59c1f21368f8e289af3f4f69ee999aa9ca94b4199e2f07105540932d00e965 would be named only if S-a is taken.

## 5. Measures, coverage bar and score bars (copied unchanged from attempt 1)

No measure, threshold, rule or scorer text is changed in this draft.

- Bar measures M1, M10, M4; indicator only M2, M5; RL not assessable (declared, attempt 1 file lines 129 to 133 and
  264 to 266); M1m, M7p, M7r, M8 on their fixed lines, raw (lines 267 to 270; frozen 5.7).
- Coverage: D-871, per arm one row per scored proposal, `tools/coverage_check.py` unchanged; above 5 percent not
  answered: that arm gets no score (attempt 1 file lines 230 to 231). Oddity alarm: more than half not answered for a
  reading reason, "okuma hatasi olabilir", no score (lines 232 to 236; NEG-READING-A). Either arm with no score:
  every measure inconclusive, no bar, exit 4 (lines 237 to 240).
- Score bars: G = cloud minus B1, raw, two-sided 95 percent paired BCa cluster bootstrap, items as clusters, 2000
  resamples, seed 20261113; interval including zero or G not above zero: no bar, "inconclusive" (frozen 5.1 and 5.2);
  otherwise bar_S = S(B1) + 0.5 x (S(cloud) - S(B1)) on the scaled figure with the attempt 2 set's own floor and
  ceiling (frozen 5.3; attempt 1 file lines 256 to 263). The factor 0.5 is fixed (frozen 5.6). D-842 form: 0.10
  (`BAR_MARGIN`), read as in D-1105 (attempt 1 file lines 272 to 277).
- Chance test D-872 (10,000 shuffles, seed 20261121) beside every label figure; paired sign-flip information only.
- Health tests H1a to H4 and the narrow-scale rule (frozen sections 4 and 6) recounted free on whatever set is chosen,
  before any arm; "healthy" is not carried from attempt 1 unless the set is the same 22 (S-a).
- The table of attempt 1 file section 6 and the outputs of section 8 apply unchanged, filled after scoring only.
- Settings unchanged: `open_stance_m4` false; headline base per D-1091 and D-1106; bound code and freeze tag are those
  of attempt 1 (fc3ff657, v1.0-beta-freeze) UNLESS a candidate change in section 3 forces a new bound commit and a new
  freeze gate result: any such change is named here with its new hashes before the request.

## 6. Arms

- B1: the bare model, group b1, sealed exposed bundle on a rented A10 (B1-ARM-A), launch folder NEG_DEV22_B1's
  pattern, 4-item smoke then the part; unchanged unless C3 or C4 is taken (then re-sealed).
- Cloud: `cloud_reference_b1.py run-negotiation`, same prompts file, live model id and deprecation check read at run
  time, cap, approval heading and --max-calls as for the set size (attempt 1: 2.00 USD, "2026-11-29 18:35 +0300", 22
  calls). The 2.00 USD approval named development items only; whether it covers a second run is the operator's to say
  (Q3). Cost forecast recomputed from the new token sum.
- Shimmer: not read (frozen 5). No arm on a v2val_1 item (D-1108).

## 7. Order of steps and what is unpaid

1. Unpaid, laptop or fixtures: decide the change and the set (this file, the review, the operator's word); C1 code and
   proof; C2 listing; a reading-check sample extended for any new reading form (a launch folder declaring a measurement
   names its reading_check, NEG-READING-A line 1663).
2. Unpaid, free counts on the chosen set (role S): constant floor, rule ceiling, undecidable share, narrow test, D1 to D4,
   H1b, H1a to H4 where labels exist. For S-b or S-c: labelling of new items is API (Opus and Haiku, D-1013) and has
   its own caps; for S-a nothing new.
3. Unpaid: pre-registration FINAL after two blind reviews; SHA-256 recorded under a decision id before the B1 request
   and before the cloud intent is opened (attempt 1 pattern, header lines 5 to 6). Prompts built, token counts, digests.
4. Unpaid gates: bound-code gate, re-seal if C3 or C4 (the re-seal itself is a rented step).
5. Rented: B1 seal, smoke, part (attempt 1 forecasts 0.98, 0.70, 1.40 USD, each under 5 USD, D-708); recompute for any
   new cap.
6. API: cloud arm under the D-1113 conditions (API total within the 120 USD ceiling, monthly 100 USD limit and its 1
   Dec 2026 03:00 reset, provider balance; attempt 1 file lines 294 to 305).
7. Unpaid: scoring by role S in the attempt 1 order (known sample, coverage, wrapper, figures, chance test, G).
8. Unpaid: record result with SCORE.json hash; issue updates.

## 8. Limits

- Same limits as attempt 1 (made-up items, shared Claude family across generator, labellers and the cloud arm,
  n small, "inconclusive" final). The set is a subset or a new draw as chosen in section 4.
- If C1 is the only change, attempt 2 measures a changed reading of replies, not a changed system; the report says so.
- Attempt 1's drop reasons guide the candidates; they are 14 and 11 or so rows on 139 and do not show a cause.

## 9. Open questions for two blind Opus agents

1. May attempt 2 reuse the 22 items under the rules? Attempt 1 file line 39 (inconclusive is final for this reading, no
   item added, no rule lowered) and frozen lines 28, 221, 268 (fresh whole-set draw on regeneration) do not answer this
   for a declared change of arms. Does a declared change on the same 22 items count as attempt 2, or must the set be
   new (S-b, S-c)? Does S-b (22 plus 26) count as "a fresh draw of the whole set"?
2. Is re-scoring attempt 1's saved replies under a widened answer_form (C1) permitted at all, or is any read of those
   replies under a changed reader outside attempt 2 and to be barred (peeking)? If permitted, would it be a separate
   unpaid "reading audit" with no bar written?
3. Which candidate changes (C1 to C5) are in attempt 2, and in what combination? Does a change to the question asked
   (C4, a reasoning method) change the system so that its bar cannot be carried to validation unless every arm,
   including Shimmer, uses it?
4. Cloud money: does the 2.00 USD approval of 29 Nov 18:35 cover a second cloud run, or is a new yes needed from the
   operator? Same for rented steps under the standing 5 USD pre-approval (D-708). Is a larger output cap (C3) inside the
   cloud cap?
5. Is the oddity alarm separate from the coverage bar so that a share under half but above 5 percent keeps its present
   outcome (no score) in attempt 2, with no softened bar? (This draft copies it unchanged.)
6. Should attempt 2 set a pre-declared stop rule for an attempt 3 (D-966 style: no third try after a failed attempt 2)?
7. Should coverage be checked free first (a unpaid fixture or a 4-item smoke on the changed arm) with the smoke's own
   coverage figure pre-declared as a go or no-go for the 22-item part?
