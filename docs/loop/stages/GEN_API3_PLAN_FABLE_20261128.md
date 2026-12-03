# GEN_API3 (18-item Claude API generation step): Fable's plan, 28 Nov 2026 14:40 +03:00

Planning only (Fable read, proposed, wrote nothing). Open choices O1 to O9 go to two blind Opus agents. Sources read: external/s05/GEN_API2 (launch.py, lead_steps.py, README.txt, run_values.json, test_launch.py, close_killed.py, fill_check.py), the FINAL 6-item pre-registration, GEN_API_V2_PREREG_20261127.md, DECISIONS D-1021, D-1022, D-1045, D-1049, D-1050, D-1052, D-1058, D-1065 to D-1071, tools/loop/suite_launch.py, external/s05/GEN_API2_RENTED/manifest.json.

## Three findings (the task is a small code change, tier 1)

- F1. A 20.00 cap is refused as written: launch.py money_problems (lines 753 to 754) `if not (0 < STEP_CAP_USD < SINGLE_STEP_USD)` with SINGLE_STEP_USD = 5.0; D-1058 "each step still stays under 5 USD". The operator's own 20.00 line (D-1045, D-1068) is the exception; code and a decision must say so.
- F2. The runner takes only the FIRST n cards: selected_cards (line 512) `sorted(...)[:COUNT]`; draw() (line 964) refuses when the card folder exists (48 cards of v2dev_1, drawn 27 Nov). "The next 18" needs an offset and a way to write a draw summary without drawing.
- F3. D-1022 (DECISIONS line 9967): "Two earlier rounds (AM-5) are needed before the 24-item step, under a new dated file." The bound commit ba91ceef writes one earlier round only. If this 18-item step is that "24-item step", it cannot run on ba91ceef today (O3).

## 1. Which 18 cards

- Recommended: the next 18 of v2dev_1 in recorded (seed) order, positions 7 to 24. D-1045 calls it "the other 18 items"; the 27 Nov file records the 48-card folder digest (3c78668d...) before any reply existed; no new draw or seed base.
- First 18 including the 6: rejected (replies on those 6 exist; the 27 Nov file says the later step's floors are "fixed without reading these 6"; pays twice).
- Fresh draw: rejected (draw refuses over an existing folder; fallback only if the folder digest no longer matches).
- The 18-item targets are committed as a DRAFT before the 6-item measure is read.

## 2. Constants

- COUNT = 18, new START = 6 (seed-order index 6 to 23); slice `[START:START + COUNT]`; refuse a folder under 24 cards.
- (b): 3 of 6 is 0.50, so 9 of 18 (O2). (a) 0.80, (c) 0.90 in band 0.30 to 0.70, (d) unchanged.
- Cap: STEP_CAP_USD = PREREG_CAP_USD = 20.0. Per call 0.003984 (killed run 1.00 / 251) and 0.003945 (probe 0.090726 / 23). Expected 18 x 58.5 = 1,053 calls, about 4.2 USD; extrapolated worst 18 x 123 = 2,214 calls, about 8.8 USD; cap bound 20.00 / 0.003984 = 5,020 calls. Running total 11.69 + 2.00 + 20.00 = 33.69 of 80 (D-1058).
- F1 form: APPROVED_STEP_USD = 20.0 and `0 < STEP_CAP_USD <= APPROVED_STEP_USD`, the docstring naming the operator's line; optional guard: preflight requires the approval heading to contain "20,00" (O6).
- call_margin_seconds 60 unchanged.
- deadline_seconds: 2,214 x 9.6 + 60 = 21,314.4 s, so 21,600 (6 h), headroom 285.6 s (7,200 x 3 gives the same). Expected 1,053 x 4.78 = 5,033 s (84 min); at the probe mean 5.09 s, 5,360 s (89 min). fill_check line: `2214 calls x 9.6 s + 60 s = 21314.4 s against deadline 21600 s`.
- Better worst case (O8): launch.py expected_fields (line 1270) with retries_per_field = 1 may give a structural call bound per card; a new unpaid select step records planned calls (counts only). Rule written in the DRAFT: worst calls = structural bound if computable, else 18 x max(123, largest per-item count of the 6-item run); latency = max(9.6, 2 x the 6-item run's seconds per call); deadline = product + 60, rounded up to the next 600.
- Names: PREREG_REL docs/loop/stages/GEN_API_V2_PREREG_GENAPI3_20261128.md; RUN_VALUES_REL, LEAD_REL, RUNNER_REL under external/s05/GEN_API3/; INTENT_NAME S_GEN_API3_V2_INTENT.json, HANDBACK_NAME S_GEN_API3_V2_HANDBACK.json, SPEND_LINES_NAME S_GEN_API3_V2_SPEND_LINES.jsonl; session 'GEN_API3'; keep RUN_ID_FORM gen-api1-v2-<12 hex> and schema names (O5).
- run_values.json: approval_day 2026-11-28, deadline 21600, margin 60, approval_heading from `lead_steps.py excerpt --find` on the 11:07 eighteen-item heading, new GEN_API3 folders outside the main checkout, the rest TO_FILL.

## 3. Folder: new external/s05/GEN_API3 copied from GEN_API2; GEN_API2 never edited

- Record GEN_API2's LF SHA-256 values before the copy and re-check after (launch.py c341cf12..., lead_steps.py d53637e0..., test_launch.py b80391a4..., close_killed.py fae2b25b..., fill_check.py 793afd7b...). Copy the .py files and README only.
- launch.py: docstring; COUNT, START; slice and message; cards_problems; a new unpaid step `select` (writes inputs/draw_summary.json from the existing folder: refuses unless 48 cards with digest 3c78668d..., unless positions 1 to 6 digest equals 63a4a7b4... pinned as EARLIER_CARDS_SHA256; records cards 18, cards_sha256, slot counts, class mix, key_status, planned calls; never overwrites); paths; hand-back names; caps and the F1 check; TARGET_ITEMS_ASSEMBLED; d_status text count-free (line 1495); session; GO_DECISIONS (O6); steps table (line 1601).
- lead_steps.py: docstring (cap 20.00), module name in _load_launch, the FLAG text (line 361).
- close_killed.py (GEN_API3's copy): target GEN_API3. fill_check.py: refuse a to_lead_dir equal to GEN_API1's or GEN_API2's.
- README.txt rewritten; run_values.json per above.
- test_launch.py proofs with new expected figures (GEN_API2 line numbers): 260; 294 to 295 (fixture seed base must give positions 7 to 24 with conditional and earlier slots); 556 to 557; 580, 599; 604 to 614 (redesign as a (b) miss at 8 of 18); 801, 867 to 868; 1145; 1239 (api_calls == 19, recompute); 1519 to 1520; 1553; 1654 to 1655; 1726 (F1 form: 20.01 refused); 1736 to 1739; 1779 to 1781; 1804 to 1805; new proofs: positions 1 to 6 never selected; select refuses a changed folder, under 24 cards, a first-six digest mismatch, an existing summary; GEN_API3 hand-back names. The total N is read from the first full run.
- test_close_killed.py: GEN_API3 target proofs; test_fill_check.py: the two-folder refusal and the 2,214 line.
- Two code reviews (Opus and Sonnet) of the diff against GEN_API2, then a fix round, before any hash enters the pre-registration.

## 4. Pre-registration

- New file docs/loop/stages/GEN_API_V2_PREREG_GENAPI3_20261128.md, committed as DRAFT before the 6-item measure is read (cards, targets (a) to (f), cap, the deadline rule); FINAL later with hashes; neither earlier file edited.
- Carried word for word: the Generator line form (`- Generator: claude-sonnet-4-6 (registry tool_roles`, read by the runner's regex); mode and sampler; declared choices D-1019, D-1020, D-1022; (a), (c), (d); "Fixed now and never changed after the step"; Recorded only; bound commit ba91ceef and its seven file hashes; the deadline mechanics; threat model; labelling (D-1032, D-1057); limits; the 18:41 amendment of (f).
- Changed: title and status; decision ids; what is already known (the 6-item outcome as counts only, setting no target); cards (positions 7 to 24, digests, slot counts); (b) 9 of 18; (e) exactly one line `(e) Cost: a cap of 20.00 USD` with the F1 exception; (f) no infrastructure retry, any stop holds; run values with their arithmetic; bound files lines for GEN_API3; test totals; approval heading and day; the batch minimum of 16 (O4); the midnight sentence (O1); the F3 ruling.

## 5. Order before money

- Gate 0: from the Linux suite on, nothing starts until the 6-item hand-back is read and every D-1070 Q2 condition holds.
- Now: DRAFT committed; a Sonnet builder builds GEN_API3 on fakes; laptop-light runs only (test_fill_check.py, test_close_killed.py).
- Reviews, fix round, final bytes; runner snapshot; records backup.
- Role S prep (unpaid): clone at ba91ceef, briefs copied, `launch.py select`; counts and the 18-card digest into the pre-registration.
- Linux suite: external/s05/GEN_API3_RENTED/manifest.json, dry run, then --execute; about 20 to 30 min, 0.45 to 0.65 USD (GEN_API2's was 10 min, 0.215 USD).
- Windows suite at a clean ba91ceef worktree, 15.5 GiB free; D-1071 Q1 rule reused; allow 1 to 2 hours.
- FINAL with hashes and both totals, tier 1 check (two blind Opus).
- Lead steps: fill run values, excerpt, open (the 20.00 intent, only now), snapshot --write, LEAD_GO, fill_check --worst-calls 2214 --latency-seconds 9.6, copy to role S.
- Preflight alone in plain cmd.exe (no marker), generate within 30 minutes of the inputs, the finish session, close and the provider reading.
- Timing: earliest generate about 19:30 to 20:30 if all is green first time; expected end 84 to 89 minutes later; the 6 h worst case ends after midnight for any start after 18:00 (O1).

## 6. Risks and holds

- A 6-item miss on (a) or (b): route held, no further paid step; the DRAFT and built folder stay as unpaid work. A miss on (c) or (d): same holds, to Fable and two blind Opus. A stop: not a measurement, D-1071 Q2, a new SORU.
- Never open the 20.00 intent early.
- To verify by the lead: D-1047 item 2 says ROLE_S.md section 5 allowed generate for one named intent only; a new intent may need the operator's word written by the supervisor (a possible blocker for today).
- Three new start files, allow-list entry, role_start_check; the generate file read by hand.
- A 6 h window: sleep off for the run; the watch alerts only, never kills before 21,600 + 600 s.
- Disk for the Windows suite; the fixture rework in test_launch.py is the likeliest slip.
- Money checks at the start: provider reading, monthly limit (100 USD, reset 1 Dec), reaper line, the 80 USD ceiling; deprecations reading dated today; inputs at most 30 minutes old.

## Open choices for the two Opus approvers

- O1. Midnight: (i) start on 28 Nov, may end after midnight, latest start declared (Fable recommends, latest start 21:30); (ii) must end on 28 Nov, unreachable today with the 6 h worst case, so a new SORU for a new day (the safe option).
- O2. (b) target: 9 of 18 (recommended) or another floor.
- O3. F3: is this the D-1022 "24-item step" needing two earlier rounds? Recommended: a continuation of the 6-item step under the declared one-round choice, by a new decision; read strictly, the step holds for a new bound commit and a rented check.
- O4. Batch minimum of 16: recorded only on the 18, and on the 6 plus 18 if both complete (recommended), or assessed.
- O5. Keep the run id form and schema names, rename only the three hand-back files and the session (recommended).
- O6. F1: the cap check form (approved-figure constant, with or without the heading-text guard), the decision recording the 20.00 exception to the 5 USD step line, and whether GO_DECISIONS gains it.
- O7. Cap: keep 20.00 (recommended) or lower it toward 8.8 USD.
- O8. Deadline: fixed 21,600, or the structural bound when select can compute it (recommended), revised only by the rule in the DRAFT.
- O9. Linux suite after the 6-item result (recommended, Gate 0).
