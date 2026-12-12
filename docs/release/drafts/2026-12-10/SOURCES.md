# Sources, word counts and problem handling for the 10 December 2026 public-text drafts

Drafts only (D-1400, D-1410, D-1418). Nothing was published, pushed or committed, and no live file was edited.
"L" numbers are line numbers in docs/loop/DECISIONS.md as of 10 December 2026, 02:16; each is also named by its time
and id so it can be found if lines move.

## 1. Files

| File | Replaces | Purpose |
|---|---|---|
| README_RESULTS_SECTION_DRAFT.md | README.md lines 30 to 83 ("**Status:" to the end of "First results"), and the sentence on lines 24 to 26 | the README's status and results; the opening sentence on the selection sets made to agree with them |
| RESULTS_DEVELOPMENT_SECTION_DRAFT.md | docs/RESULTS.md line 3 phrase and line 14 heading ("of the beta"), plus a new section | the release-name fix and the development details moved out of the README; must go out with the README draft |
| MEDIUM_ARTICLE_DRAFT.md | MEDIUM_ARTICLE_DRAFT_20261203.md | the article |
| LINKEDIN_PROJECT_SECTION_DRAFT.md | LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md | the profile's project section |
| RELEASE_NOTE_DRAFT.md | RELEASE_NOTE_v0.9-preview_TEXT.md | research preview 0.9.0 note, current |
| DECK_TEXT_DRAFT.md | the 18-slide alpha deck (not in the repository) | 11 slides of text |

## 2. Word counts, old against new

Counted as whitespace-separated tokens containing a letter or digit, table cells included, writer comment blocks
excluded.

| Text | Old | New | Change |
|---|---|---|---|
| README, Status and First results | 1,283 (lines 30 to 83) | 1,005 | -22 percent |
| README plus the moved details (README part + new RESULTS section) | 1,283 | 1,005 + 1,242 | the details now sit on the linked page, as D-1410 asks; the RESULTS section is new text, not a rewrite |
| Medium article | 1,127 (skeleton body, lines 13 to 123, with writer brackets) | 862 body, 949 with the reference list | -24 percent body; -16 percent with references |
| LinkedIn project description | 304 words, 1,844 characters | 291 words, 1,726 characters | -4 percent words, -6 percent characters (the checker's caveats, findings 5 to 7, take most of the room) |
| Release note | 1,441 (lines 7 to 99) | 1,167 | -19 percent |
| Deck text | not counted: the old deck file is not in the repository | 857 (11 slides) | no comparison possible |

The LinkedIn count is the description only (paragraphs joined with blank lines), against LinkedIn's limit of 2,000
characters as recorded in the old draft (not rechecked in the LinkedIn form).

## 3. Figures and claims with their records

### Release and status

| Figure or claim | Record |
|---|---|
| Version 0.9.0, tag v0.9-preview, research preview of 3 December 2026 | D-1375 (L11478, 3 Dec 23:10); D-1374 (L11475) and its translation note (L11476); D-1393 item 3 (L11521) |
| Tag pushed 4 December, tag commit c1e6723c | Push line, 4 Dec 00:12 (L11493) |
| Gate on 935d6673: 636 checks, 619 passed, 6 skipped, 11 known failures | RELEASE_NOTE_v0.9-preview_TEXT.md line 9 (D-1306); PER_ITEM_TIME_COST_20261209.md final-gate row |
| Public snapshot differs from 935d6673 in 105 files, 10 of them code, configuration or version files | D-1402 item 5 (L11535, 9 Dec 23:10) |
| v1.0-alpha of 22 November kept as v1.0-alpha-freeze-f | README.md line 31 (current public text) |
| Quote-checked Shimmer, composed after both parts run; plain Shimmer frozen at e9cccd28 | RULES_20261201.md rule 22; D-1150 (L10975); README.md lines 21 to 28 |
| Advisor features off as shipped | CLAUDE.md NEG-POSITION-A and NEG-COHERENT-A; README.md line 16 |
| Issue releases: #259, #305, #352 beta; #292 after the beta; #340, #313 1.0 | docs/loop/private/release_rename_issues_20261209.txt |

### Items not used before

| Figure | Record |
|---|---|
| 40 items, v2val_1, "quote-checked Shimmer (before the fix)" 87541262 (the D-1245 advisor fix): M1 0.480 / 0.643 / 0.667 / 0.923, M4 0.404 / 0.462 / 0.481 / 0.532, M10 0.332 / 0.322 / 0.314 / 0.518; QS minus B1 M1 +0.163 [0.101, 0.224], M4 +0.058 [0.007, 0.124], M10 -0.010 [-0.036, 0.002]; "indicator only"; code gate failed 4 checks beyond the 11 known | Attempt 4 result, 3 Dec 03:26 (L11269) |
| M1 with the same scoring step on every arm: QS minus B1 +0.017 [-0.021, 0.055] | Attempt 4 side measures, 3 Dec 04:04 (L11277) |
| Share of QS rows taken from the bare model: 0.157, 0.135, 0.134 ("13 to 16 percent") | docs/RESULTS.md lines 50 to 54 (decisions record 3 Dec 03:42) |
| Items written by a Claude model, labelled by two Claude models; cloud reference also Claude | docs/RESULTS.md lines 21 to 26 |
| ContraDoc 14 documents, "quote-checked new Shimmer" 35ecbe91 (the D-1277 ContraDoc fixes merged 3 Dec 03:55, L11275; L11254): 6, bare 6, cloud 8 of 14; no difference shown; majority floor 0.9286 (13 of 14) | ContraDoc n41 R5 and official S9, 3 Dec 13:03 and 13:07 (L11340, L11341); commit from PER_ITEM_TIME_COST "CD_N41 at 35ecbe91" |
| 21 November, plain Shimmer alpha f1d58f93: ContraDoc 7 of 8 (0.875, p 0.249), always "no contradiction" scores 0.75; SciTab 11 of 13 answered (0.846), read a second time after a reader fault was fixed, then the coverage rule loosened after the result; 0.733 of 15 with unanswered counted wrong; conflict 0.955 on 31; open point 0.393, stance 0.299; same 20 items system 0.407 / 0.330, cloud 0.381 / 0.295; bare 120 of 197 unanswered | docs/RESULTS.md lines 91 to 142 |
| Selection sets (two-class macro-F1 at full coverage): SciTab 118 claims QS 0.7627 against B1 0.7428, +1.99 [0.09, 5.28]; SEM-TAB 409 QS 0.8424 against 0.8322, +1.02 [-0.55, +2.60]; ContraDoc fresh60 0.7833 each | Results 2 Dec 11:29 (L10961) and 11:54 (L10974); selection after seeing: D-1150 (L10975) |

### Development: negotiation dev36

| Figure | Record |
|---|---|
| Before the fixes 814ce7f8 (a) 0.617, (b) 0.625, (d) 0.392, (g) 0.171; C1 8b0e1adb 0.575, 0.575, 0.717, (g) 0.177, bar not met; B1 0.350, 0.500, 0.283; cloud 0.783, 0.792, 0.833 | dev36 C1 result, 3 Dec 16:52 (L11387) |
| C2 ce57a0e1 0.558, 0.583, 0.683; (d) line 0.70 failed | 3 Dec 20:46 (L11443); pass lines: docs/loop/stages/ND36_C2_PASS_LINE_20261203.md |
| C2 failed lines 2 to 6 (5 of 8) | C2 reading, 3 Dec 21:21 (L11448) |
| C3 12166d2b 0.558, 0.558, 0.733; guards held | 3 Dec 23:37 (L11481); commit 3 Dec 21:44 and 23:19 (L11458, L11480) |
| C3 failed (b) at least 9 and (e) at least 6 | C3 reading, 3 Dec 23:50 (L11483) |
| C2 and C3 10 to 23 points behind the cloud (computed: C2 22.5, 20.9, 15.0; C3 22.5, 23.4, 10.0); target no more than 10 points behind, met only by C3's cites own position (10.0) | the figures above; D-1411 (L11547) and D-1417 (L11561), the wording already public |
| Replay keeping unsupported entries: C2 0.692, 0.717, 0.833; C1 0.717, 0.717, 0.917; tree cb099ebd; pass line held; development replay on the items the fix was chosen on | 4 Dec 01:09 (L11503) |
| Score meanings: conflict = a_M1_sym, scored with the same step on every arm; follows own position = b_own_position.rate_follows; cites own position = d_bar (rows: the key's proposals on which the advised party holds an own position; cited: the arm's model-written piece cites one of them; missing, dropped or Python-written counts as not cited); no advice = g | external/s05/NEG_DEV36_NEWSHIMMER/nd36_score.py lines 25 to 32 and 284 to 286; tools/loop/score_completeness_specs/dev36.json; L11387 ("(d) bar") |
| Single-answer readings (all counts in the RESULTS draft table) | 3 Dec 17:25 (L11397), 21:21 (L11448), 23:50 (L11483) |
| Paired reading: (a) cloud 0.82 (0.70 to 0.91), C3 0.65, C1 0.62, C2 0.43, before 0.27, bare 0.22; (e) cloud 0.92 (0.81 to 1.00), C3 0.48, C1 0.48, before 0.43, bare 0.35, C2 0.34; (b) to (d) cloud 0.88 to 0.93, local 0.27 to 0.64; kappa 0.80 to 0.87; seat drift at most 0.09; ties under 4 percent; 116 disputed pairs to a third seat; relative only; same-family readers; unparsed replies bare 1, cloud 2 | 10 Dec 02:11 result (L11559) and its correction (L11560, local arms 0.27 not 0.28); D-1418 (L11562) |
| Paired score: 1 win, 0.5 tie, 0 loss, averaged | docs/loop/stages/drafts/PAIRED_READING_DESIGN_20261209.md section 7.4 |

### Development: causal questions and ContraDoc splitting

| Figure | Record |
|---|---|
| Fields fix (fix1): E 12 of 60 on each set, QS 20 and 13; interim form faults 16 of 25 CLadder, 14 of 24 Corr2Cause; 110 of 120 prompts ran | 3 Dec 21:31 (L11453); form faults README.md line 55 and L11409; prompts PER_ITEM_TIME_COST_20261209.md (causal fix1 row and disagreement 2) |
| Constrained decoding smoke: CLadder wrong form 3 of 5, gate FAIL, validation not launched | 3 Dec 18:19 (L11409) |
| Fix2 Corr2Cause 30: E 4 / 0 / 26, QS 4, B1 0 (no answer on 30); development step, fix chosen after results were seen; no commit given (no record ties one to this arm) | 3 Dec 22:12 (L11462); smoke 21:03 (L11445) |
| CLadder with background: B1 26 of 144 (0.181), no answer 106; E smoke failed so E did not run; QS not composed | L11462, L11445; never in one row with the registered figure: D-1339 (L11419), check 848 |
| Rationale wording: CLadder E 3 / 3 / 14, fix1 on the same 20 items 7 right, 1 wrong, 10 abstained, 2 no reply; B1 3, QS 5. Corr2Cause E 5 / 2 / 11 plus 2 calls never ran (counted wrong); QS 5, B1 0 | docs/loop/private/BETA_FINAL_TABLE_20261203.md rows 11a, 11b (no single DECISIONS result line carries these counts; the 9 Dec reading line L11537 agrees: answers 6 and 7, non-answers 14 and 13) |
| Rationale reading: CLadder answers 2 of 6 (target 0.70), non-answers 7 of 14 (target 0.60); Corr2Cause 0 of 7 and 0 of 13; B1 15 + 20 non-answers none reasonable; before: 7 of 8 answers; 0 untrue Python sentences after, 1 before; readers 1 and 2 Opus medium, third Opus high | 9 Dec 23:18 (L11537) |
| Two-by-two test not run, reason | 4 Dec 00:59 (L11501) |
| 2 ContraDoc documents missed through joined sentences | 3 Dec 22:28 (L11466) |
| pySBD: 19 of 20 documents regressed | 3 Dec 23:06 (L11477) |
| Split fix: 6 new documents, 12 of 12 runs clean, no-space cuts 10 after against 9 before, no success figure (no B1 pass) | 4 Dec 01:07 (L11502); smoke 00:24 (L11494) |

### Cost

| Figure | Record |
|---|---|
| A10 at 1.29 USD an hour; dev36 main runs 7.31 to 7.92 billed minutes and 0.157 to 0.170 USD machine per item; 0.619 to 1.145 USD per item with every Claude role session linked to the run (building, scoring, cause study, reading; list price; the lead's own sessions not recorded); causal 0.0045 to 0.0495 USD; ContraDoc 0.1659 to 0.2275 USD per document | docs/loop/stages/drafts/PER_ITEM_TIME_COST_20261209.md main table, disagreement 5 and plain statement |

### Fine-tuning and literature

| Claim | Record |
|---|---|
| Two local models carry pinned adapters: producer checkpoint 168 and auditor checkpoint 896; auditor quality gates not passed | config/final_models.json lines 4, 30, 109 |
| Judge runs the base Phi-4 with no adapter | config/agent_registry.json line 25 |
| Phi-4 adapter of 1 December: no valid reading inside Shimmer | README.md lines 116 to 120 |
| Cho et al. quote, arXiv:2607.26654, venue not confirmed, what it does not claim | docs/release/drafts/MEDIUM_LITERATURE_20261203.md lines 65 to 76 |
| Rebedea (NeMo Guardrails), Gao (ALCE quote), Bianchi (NegotiationArena) | MEDIUM_LITERATURE_20261203.md lines 117 to 118, 150 to 151, 162 to 163 (all marked verified there) |
| Hypotheses on indirect red-line breaches and round-to-round links | D-1340, D-1341 (as worded in the old Medium draft, section 7) |
| Standing check that each output makes sense and each reason is tied to its output and the item | D-1415 item 1 (L11551) |

## 4. The two problem lists and what I did

R1 = PUBLIC_TEXTS_READ_R1_20261209.md, R2 = PUBLIC_TEXTS_READ_R2_20261209.md.

### Problems both lists name (all fixed in the drafts)

| Problem | R1 | R2 | What I did |
|---|---|---|---|
| "12 to 17 points behind the cloud" mixes versions | A3 | X1 | Removed everywhere. Per-version wording only: C2 and C3 10 to 23 points behind (the wording already public since D-1417) |
| Blind-reading paragraph mixes three readings, hides drift, keeps an overturned claim | A4 | X3 | The README gives the drift in one sentence. The RESULTS draft shows the three readings in separate columns, with C2's own reading and the C1 re-read. The overturned "C1 far more coherent" claim is dropped |
| C2's failure understated | A5 | X3, deck list | "5 of 8 lines failed", and which ones |
| "Measures behaviour under pressure" | A6 | X5 | Dropped; every text says no measure of pressure exists yet and M4/M10 measure prediction |
| Cho et al. stated beyond the paper; "closes this gap" as fact | A7, A8 | X4 | Cho quoted from the abstract, worded inside the paper, cited as an arXiv preprint; the thesis is a hypothesis |
| Strongest results missing (40-item validation, 21 Nov untouched) | A1, A2 | X8 | Both lead the README results and the deck. The 40-item result is also in the release note, Medium and LinkedIn; the 21 November results are not in the release note, Medium or LinkedIn. Each with caveats, bare and cloud beside where they were run |
| Corr2Cause "4 right, none wrong" without the 26 unanswered | R1 T2 #6, T3 #4 | L-2, R1-9 | Every mention says 26 declined; the RESULTS draft gives 0.133 at full coverage (the README gives the counts only) |
| Weak-figures rule against D-1400 | A10 | X6, X7 | Settled by D-1403 (newer word): every public figure kept with caveats or corrected; no new weak figure. Writer headers carrying the old rule are gone |
| Release note lags the README (restore, rationale, split rows; split "not yet measured") | T6 #2, #3 | N-2 | Rewritten: split fix ran, no success figure; restore and rationale steps included |
| Gated commit not public; tag commit missing | T1 #11 | R1-2 | Tag commit c1e6723c given; the gate's commit and the 105-file difference stated |
| Alpha naming without a gloss; stale "current state" | T1 #12, #13 | X10 | Status line glosses v1.0-alpha as an earlier freeze under an older scheme. The desk bullet (line 130) is outside my section: not changed |
| ContraDoc n41 only in the release note | A13 | N-5 | Now a main README row with its caveats, and in every text that gives evidence |
| Phi-4 named as a tuned part of Shimmer | A12 | R1-14 | Medium and LinkedIn corrected (pinned adapters named; judge without adapter). The README "Fine-tuned local models" section is outside my section: see 5.2 |
| Coverage-refusal sentence contradicts the table | A11 | R1-12 | My section follows rule 20 (unanswered count as wrong). The README "How figures are checked" section is outside my section: see 5.1 |
| Void steering rows lead the table; table in layers | T1 #7 | R1-4, R1-5 | Older development rows (rows 40 to 43, 56) leave the README for docs/RESULTS.md, where they already stand with their caveats (RESULTS.md lines 156 to 160); the README links there. One table per kind, newest results first |
| Undefined measures and internal labels | T1 #9, #19, #21; T6 #12 | R1-13 | (a), (b), (d), (e), M1, M4, M10 defined where used; decision ids and subset ids removed from public text |
| Release-name problems in linked files (RESULTS "of the beta", CHANGELOG "1.0.0b1", website) | A14, A15 | X9, X10 | Not in my outputs; see 5.3 |
| Medium skeleton unfinished (brackets, no title, empty sections) | T2 #10 | M-6 | Written as one article with a chosen title |
| README_UPDATE_DRAFT.md and the narrative skeleton | T4, T5 | U-1 to U-5, S-1 to S-4 | Not rewritten (not among my outputs). Recommendation: mark README_UPDATE_DRAFT.md superseded; the skeleton's items 1 to 4 are reworded in the Medium draft's frame (problem inside the paper, thesis as hypothesis, measure as it is today, evidence led by the 40 items) |

### Problems only one list names

| Problem | Source | What I did |
|---|---|---|
| CLadder "with background" in one row with the registered "graph withheld" 35 of 144 | R2 X2 | Already fixed in the public README (D-1417). In all drafts the registered figure is never stated; the background figure stands on its own, with one sentence that it is never set beside the registered result |
| Constrained-decoding row says "no separate result" though its smoke check failed | R2 R1-11 | Corrected: smoke check failed, step not run further |
| Off-as-shipped advisor features described as how Shimmer works; "every advice tied to a reason and a source" | R1 A9 | Each text separates "as shipped" from "built, off as shipped, measured only in development"; the "every advice" sentence is gone |
| Restore replay shown without its caveat | R1 T1 #5, R2 R1-8 | Caveat: changes scoring not advice, no new model call, chosen on these items, not a result against an earlier pass line |
| "The fix" names two different fixes | R1 T1 #6 | "Before the coherence fixes" names the arm; the 12-conflict pilot paragraph is dropped (its figures stay in RESULTS.md) |
| No commit for C3 and restore | R2 R1-7 | C3 12166d2b; restore tree cb099ebd |
| Quote-checked SciTab edge undersold | R2 R1-1, X8 | The selection-set figures are given, with "selected after seeing these results, so they do not confirm it" |
| Held-out M1 shown without its scoring-step caveat (website) | R2 X9 | Every text that gives M1 gives the +0.017 symmetric figure |
| Release note: #292 under the wrong release; #308 doubt printed; live-simulation date; spend line with a lifted ceiling; "credentials stay in 1.0"; internal tag disclosed; "validated" | R1 T6 #6 to #9, #11; R2 N-1, N-6, N-8, N-9 | #292 under "after the beta"; #308, the simulation line and the internal tag dropped; the spend total replaced by per-item cost (the ceiling no longer exists, D-1384 L11504); "come in 1.0"; "measured", not "validated" |
| Pre-registration offered as a LinkedIn skill | R1 T3 #10 | Replaced by "Research design" |
| Medium section 7 third bullet not one of his hypotheses | R1 T2 #13 | Dropped |
| Knowledge-graph line "only 12 of 60"; desk bullet repetition and stale alpha snapshot; line 16 bullet | R2 R1-15 to R1-17, R1 T1 #20, #22 | Outside my section of the README: not changed (see 5.4) |

## 5. What I could not settle

1. **README "How figures are checked" (lines 85 to 92) still says a figure is refused above 5 percent missing and that
   each figure carries a permutation test.** It contradicts rule 20 and my results section. It is outside the part I
   was asked to replace, so I left it. Suggested text, for your decision: "Unanswered items count as wrong, and that
   full-coverage figure is reported for every arm (since 2 December 2026; earlier figures used a 5 percent coverage
   rule, named where it applies). A label-permutation test (`tools/chance_test.py`) is reported where it was run.
   Confidence thresholds are fixed before the measurement they govern; one chosen afterwards is labelled so."
2. **README "Fine-tuned local models" names Phi-4 "(the judge)" as tuned** and sets the adapter's 0.8583 beside plain
   Shimmer only. Shipped, the judge has no adapter, and on the in-Shimmer reading quote-checked Shimmer without the
   adapter scored 0.8624 against 0.8578 with it (a run ruled not valid; R2 R1-14 cites L11088, which I did not reopen).
   Outside my section; needs its own short fix.
3. **Linked files disagree with the drafts:** the RESULTS.md heading and line 3 are now covered by the RESULTS draft;
   CHANGELOG.md says "1.0.0b1" and that the untouched results "are on the README"; the
   website says "beta version" and "The final test set has not been run yet." These should change in the same push.
4. **The README draft depends on the RESULTS draft** (anchor #development-results-december-2026). If only the README
   goes out, figures now public in the README (restore replay, causal step tables, CLadder background, ContraDoc split,
   reading counts) would leave public view. Both go out together or neither.
5. **Rule 22 asks for kept and taken counts beside every quote-checked figure.** I found them only for the 40-item
   measurement. For the 14 ContraDoc documents, the three selection sets and the causal QS figures, no record line I
   read gives them, so they are not shown.
6. **Settled:** scorer (d) was confirmed from nd36_score.py (d_bar: the advice cites the party's own position where it
   holds one); the drafts now call it "cites own position".
7. **Paired reading ranges:** the record gives ranges only for the cloud model on (a) and (e). The drafts make no
   ordering claim among the local arms for that reason.
8. **New public fact:** that the gate ran on 935d6673 and the public snapshot differs from it in 105 files (D-1402). It
   is true and honest, but it is new to the public texts; your call whether it goes in the README or only in the
   release note.
9. **Medium related work** is written from the verified literature list; D-1343 says it goes in on your word. The Cho
   et al. quote comes from the abstract; its place in the body of the paper is not located.
10. **Deck:** the 18-slide alpha deck is not in the repository, so its figures were not checked and no old word count
    exists. Your LinkedIn slide posts were not read (D-1415 item 2: their text has to come from the supervisor).
11. **LinkedIn's 2,000-character limit** was not checked in the form; the draft is 1,726 characters.
12. **CLadder rationale counts** (rows 11a and 11b) come from the private final table, not from a single DECISIONS
    result line; the 9 December reading line agrees with them.

## 6. Checker findings (fresh Opus high reader, drafts at 36d2c78d) and what changed

| # | Change made |
|---|---|
| 1 | README and RESULTS: "Each fix was chosen after earlier results were seen; some steps ran on new items, but none is confirmatory." |
| 2 | README draft now carries a replacement for live README lines 24 to 26: close to the bare model and not shown above it, except on SciTab, where it is slightly above. |
| 3 | Release note and deck: "Claude role sessions linked to the run (list price; the lead's own sessions are not recorded)"; "reading is most of the cost" dropped. SOURCES cost row says what the column holds. |
| 4 | e222381a removed from the release note and from SOURCES; the Corr2Cause row carries no commit. |
| 5 | Medium, LinkedIn, release note and deck now give "indicator only" and the 13 to 16 percent bare-model share; release note and deck give the 4 extra failed checks. |
| 6 | LinkedIn: prediction not advice quality; Claude wrote and labelled the items and the cloud model is Claude; on 14 ContraDoc documents no arm differed and all scored below the most common answer. |
| 7 | LinkedIn, Medium and deck: the quote check and bare-model answer are applied after both have run; a single review run is the review part only (docs/RUNTIME_REFERENCE.md lines 25 to 30). |
| 8 | Medium, release note and deck label the Corr2Cause 4 of 30 a development step with the fix chosen after results were seen; Medium adds bare 0 (no answer on 30) and no cloud run. |
| 9 | Medium and deck: the most common answer would score 13 of 14. README and deck: always "no contradiction" scores 0.75 on the 21 November 8 documents. |
| 10 | README and deck: SciTab "11 of 15 (0.733, unanswered counted as wrong)"; the loosening is attached to 0.846 on 13 answered, read twice after a reader fault was fixed. |
| 11 | RESULTS: fix1 on the same 20 CLadder items 7 right, 1 wrong, 10 declined, 2 no reply; interim form faults 16 of 25 and 14 of 24; split fix 10 cuts against 9. |
| 12 | RESULTS: fields fix "10 of 120 prompts did not run". |
| 13 | Versions named as the records name them: "quote-checked, before the fix, 87541262" and "quote-checked new Shimmer, 35ecbe91" in README, release note, Medium and deck. I did not write "after the 2 December fix": L11275 and L11254 show 35ecbe91 is the merge of the ContraDoc fixes of 3 December (03:55), and the README says so. LinkedIn names no version, to stay within its length. |
| 14 | README paired-reading paragraph: "The arms ran under different prompts." Also added to the release note and deck. |
| 15 | Medium: the paired reading "cannot turn a missed pass line into a pass". Also in the deck. |
| 16 | RESULTS: "the local arms' ranges overlap one another". |
| 17 | README: SEM-TAB "close to the bare model, not shown above it (+1.02 points, range -0.55 to 2.60)"; SciTab names two-class macro-F1. |
| 18 | Medium: "direct measures of advice quality come in the beta" dropped (no record ties them to the beta). |
| 19 | LinkedIn and Medium: "Two of the local models carry pinned LoRA adapters trained on 4-bit copies (QLoRA)"; Medium adds the auditor's gates and the base Phi-4 judge. |
| 20 | LinkedIn and deck: Cho et al. "after supervised fine-tuning"; Medium glosses SFT. |
| 21 | LinkedIn: "beside the bare and cloud figures wherever they were run". |
| 22 | Scorer columns renamed Conflict (scored alike for every arm), Follows own position, Cites own position in README, RESULTS, release note and deck; (a) to (e) now mean only the readers' criteria, defined where used and on the deck slide. |
| 23 | (d) confirmed from external/s05/NEG_DEV36_NEWSHIMMER/nd36_score.py (d_bar): the share of proposals where the party holds an own position and the advice cites it. Conflict is labelled as scored the same way on every arm. |
| 24 | "one coherent piece of advice" everywhere; the deck says "Readers judge". The feature name became "the coherent-advice variant". |
| 25 | README, RESULTS, Medium, release note and deck: the target is no more than 10 points behind, and only C3's cites own position meets it (Medium: "only one of their scores meets it"). |
| 26 | Medium trimmed (Kıcıman and the Jin papers and their references cut, sections merged): 949 words with references against 1,127, 862 body only. |
| 27 | RESULTS draft carries the replacement heading for docs/RESULTS.md line 14 and the line 3 phrase. SOURCES rows on the strongest results and on Corr2Cause 0.133 corrected. |