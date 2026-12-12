# Public texts, first independent read (reviewer 1 of 2), 9 December 2026

Read-only problem list under D-1399 item 4, D-1400 and D-1401 (first read: problem lists only). Nothing was rewritten and no other file was edited. The rewrite waits for the new results (D-1401). The other reviewer's file was not opened.

## What was read

Each text was read start to end as one whole:

- T1 README.md (154 lines; identical in its structure, status line, 17 table rows and the "12 to 17" sentence to the public README on GitHub main, fetched read-only on 9 December)
- T2 docs/release/drafts/MEDIUM_ARTICLE_DRAFT_20261203.md
- T3 docs/release/drafts/LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md
- T4 docs/release/drafts/README_UPDATE_DRAFT.md
- T5 docs/release/drafts/NARRATIVE_SKELETON_20261203.md
- T6 docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md

Sources checked against: docs/loop/DECISIONS.md (D-1312 to D-1401, and the result lines of 3 December 21:21 and 23:50), docs/loop/RULES_20261201.md, docs/loop/private/BETA_FINAL_TABLE_20261203.md (the research-preview result table, cited below as "final table, row N"), docs/loop/private/CLOUD_GAP_TABLE_20261203.md, docs/RESULTS.md, docs/release/drafts/MEDIUM_LITERATURE_20261203.md, docs/loop/stages/drafts/ISSUE341_LANGUAGE_REVIEW_20261203.md, docs/loop/private/release_rename_issues_20261209.txt, config/final_models.json, config/agent_registry.json, VERSION, CITATION.cff, CHANGELOG.md.

Live pages (read-only, text treated as data, nothing sent but the public URL): the public GitHub README (raw, main), seckinozbek.com and seckinozbek.com/projects. No Medium article URL or LinkedIn URL is named in docs/release or in the ISSUE341 drafts; the #341 review recorded Medium as HTTP 403 and LinkedIn as a browser check, so neither was fetched now. Whether a GitHub release page for v0.9-preview carries the release note could not be checked (the gh call was refused by the permission system).

Severity: High = a wrong or unsupported fact, a missing main result, or a contradiction a reader will see; Medium = stale, layered, incomplete caveat or naming; Low = wording, inner terms, style.

Em dashes: none found in any of the six texts (grep for the em dash character over README.md and docs/release/drafts/*.md returned nothing).

---

## A. Problems across texts (read these first)

A1. High. The main validation result is missing from every text except RESULTS.md and the website. RESULTS.md opens with the 3 December negotiation measurement on 40 items not used before (v2val_1, quote-checked Shimmer commit 87541262): M4 bare 0.404, QS 0.462, QSR 0.481, cloud 0.532; QS minus bare +0.058 (0.007 to 0.124), QSR +0.077 (0.019 to 0.125); M1 gains mostly from the scoring step (D-1248 caveat); M10 no gain. README (T1), Medium (T2), LinkedIn (T3) and the release note (T6) do not mention it. The live projects page does show it. This is the one result on items not used before, so leaving it out undersells (D-1342) and breaks D-1400 ("every figure kept with its caveats and the bare and cloud figures beside it"). Source: docs/RESULTS.md lines 14 to 89; seckinozbek.com/projects ("Negotiation advice in the beta version, measured 3 December 2026").

A2. High. The 21 November untouched-item results (plain Shimmer, alpha f1d58f93: ContraDoc 0.875 on 8, SciTab 0.846 on 13 answered of 15 with the loosened coverage caveat, conflict 0.955 on 31 synthetic items; open point 0.393 and stance 0.299 level with the cloud on 20 items) are in no text of this set. CHANGELOG.md (linked from the README) still says they "are on the README". The README instead keeps two void steering-subset rows from older code. Source: docs/RESULTS.md lines 91 to 144; CHANGELOG.md v1.0-alpha entry.

A3. High. "12 to 17 points behind the cloud model" (T1 line 70, T2 section 4, T3 evidence paragraph, T6 Measured results) is a best-of across versions: (a) 0.617 and (b) 0.625 come from the pre-fix arm 814ce7f8, (d) 0.717 from C1 (CLOUD_GAP_TABLE line 36). That combines figures from different Shimmer versions, which T1 itself says it never does ("Figures from different Shimmer versions are not compared"). The latest versions are further behind: C3 is 22.5, 23.4 and 10.0 points behind (0.558, 0.558, 0.733 against 0.783, 0.792, 0.833); C2 is 22.5, 20.9 and 15.0. The restore replay (final table row 12) puts C2 within 9.1, 7.5 and 0.0 points and C1 (d) above the cloud, so the sentence also contradicts T1's own row 44. Source: final table rows 2 and 12; README line 47 cloud figures.

A4. High. The blind-reading paragraph (T1 lines 63 to 69, copied into T4 and partly into T6) mixes three readings and shows two. Reading 1 (17:25) is given in full; reading 3 (23:50) is given; "the reading before it" figures for cloud (24, 22, 15, 12) and bare (23, 6, 6, 4) are from reading 2 (21:21) with the strategy criterion silently dropped. The drift note says the pre-fix coherence "moved from 24 to 12", but the reader only sees 0 (reading 1) and 12 (reading 3); the 24 is from the unshown reading 2. The larger drifts are not named: pre-fix coherence 0 to 24 (+24), C1 strategy 16 to 5 (-11), pre-fix source 19 to 9 (-10). C2's own reading (24, 3, 2, 9, 2) is not shown, and C1's re-read (26, 4, 5, 12, 3) is not shown. Source: DECISIONS result lines 2026-12-03 21:21 and 23:50.

A5. High. C2's failure is understated. T1 row 46, T2 and T6 say only that the (d) line of 0.70 was not held. The reading of 21:21 records pass lines 2 to 6 failing (the reader lines raised to (b) at least 13 and (d) at least 19 by D-1337 amendment A1 among them); only lines 1, 7 and 8 held. Source: DECISIONS 21:21 result line; D-1337.

A6. High. The claim that Shimmer's negotiation benchmark "measures behaviour under pressure" (T5 item 3, T2 sections 3 and subtitle, T3 "To measure behaviour under pressure, I am building...") has no support in the records. No measure of in-context pressure or conflicting instructions exists; M4 and M10 measure prediction of the next round (T1 Future directions says so, issue #351), and the advice-quality version is planned. The narrative's bridge from Cho et al. (in-context pressure) to the benchmark therefore rests on a property the benchmark does not have yet. Source: README lines 146 to 149; RESULTS.md lines 114, 136 to 144.

A7. High. The Cho et al. framing goes beyond the paper in T3 (opening sentence: "Values placed in a language model through training can weaken under pressure"), T2 (title option 2: "Values trained into a model weaken under pressure") and T5 item 1 ("Placing values through training ... weakens"). The literature check says the paper claims only that the midtrained models' advantage over the control attenuates after SFT in those settings, and "does not say that ... values placed through training in general, break under in-context pressure". T5's own later "Citation check" section says the same, so T5 carries both the old and the corrected wording. Source: MEDIUM_LITERATURE_20261203.md lines 67 to 76; T5 lines 5 and 27.

A8. High. The thesis is stated as a result: "Oversight from outside the model ... closes this gap" (T5 item 2), "can close this gap" (T2 section 2). Nothing measured shows a gap closed; the quote-checked system is "at the bare model's level, not shown above it" on its selection sets (README line 25, rule 22), and on dev36 every Shimmer arm missed its lines. Academic restraint (D-1342) asks for a hypothesis here.

A9. High. Descriptions of how the advisor works present off-as-shipped features as the system. T3 ("The structure is given to the model explicitly from the start: a party's red lines, the sources in the document, and what affects what. Every piece of advice is tied to a reason and a source") and T2 section 2 state it as fact. T6 and T1 say the advisor's fixes and the coherent variant are "built and switched off until measured" / "off as shipped". "Every piece of advice is tied to a reason and a source" is also contradicted by the readings: right source in 9 to 11 of 26 for C2 and C3. Source: T6 lines 22 to 23; T1 line 16; final table row 1.

A10. Medium. Policy conflict on weak figures. T2, T3 and T5 apply "Weak beta figures are not written on public pages (the 1 December rule)" and drop or soften weak lines (T3 drops the causal step back and C3's failed reading; T2 drops the causal rationale regression). T1 and T6 print the weak figures. D-1400 (9 December) asks that every figure be kept with its caveats. The two rules need one reading from the operator before the rewrite. Also "beta figures" in that rule now means research-preview figures under D-1374.

A11. Medium. "How figures are checked" (T1 lines 87 to 92, restated in T2 section 3) says a figure is refused when more than 5 percent of items lack the system's own answer, and that each figure carries a label-permutation test. Rule 20 (2 December) replaced refusal with a full-coverage figure plus the gate result beside it, and T1's own table reports figures with most items unanswered (Corr2Cause E 26 of 30 no answer; CLadder background 106 of 144 no answer) and shows no permutation p for any row. Source: RULES rule 20; T1 rows 49 and 50.

A12. Medium. The fine-tuning text (T1 "Fine-tuned local models", T2 section 6, T3 LoRA line) says Shimmer's local models "are also fine-tuned", naming Phi-4 "(the judge)". The shipped JUDGE runs the base unsloth/phi-4-bnb-4bit with no adapter pinned (config/agent_registry.json; config/final_models.json pins only producer checkpoint 168 and auditor checkpoint 896, with quality_gates_passed false). T2 and T3 give the training without any of the recorded outcomes (producer later attempt short of a mark, auditor gates not passed, Phi-4 inside Shimmer not valid), so a reader infers a benefit the records do not show.

A13. Medium. ContraDoc n41 (14 documents, Shimmer 6, bare 6, cloud 8) appears only in T6, as "the official figures". It is not in T1 or in RESULTS.md, so the release note cites a figure no other public text carries. Either it goes into RESULTS and the README with its version and caveats, or the release note says where it is recorded.

A14. Medium. Release names (D-1374, D-1393). RESULTS.md heads the 3 December measurement "Final negotiation measurement of the beta"; the live projects page says "Negotiation advice in the beta version, measured 3 December 2026". Under D-1374 that work is the research preview, and "final" suggests the final test though it is a validation reading. CHANGELOG.md's v0.9-preview entry still says "The package version moves to 1.0.0b1" while VERSION and CITATION.cff read 0.9.0. Not in this six-text set, but the README links to all three, so the README rewrite should not go out while they still disagree with it.

A15. Medium. The live website still carries old claims that conflict with the README: seckinozbek.com "multi-agent system that reviews regulated documents" (no negotiation; #341 Text 3 finding 4 still open), "The final test set has not been run yet." in the opening, "A causal-inference-based extension" (#341 finding 5 still open). These are outside this set but are part of D-1400's list (website), so they belong to the rewrite.

---

## B. Per text

### T1 README.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | First results, whole section | Missing the 3 December validation measurement on 40 unused items and the 21 November untouched results (A1, A2); the opening line "development and validation material" promises validation figures the table does not contain | RESULTS.md 14 to 144 | High |
| 2 | Line 70 | "12 to 17 points behind" is a cross-version best-of and contradicts row 44 (A3) | CLOUD_GAP_TABLE line 36; final table rows 2, 12 | High |
| 3 | Lines 63 to 69 | Three readings shown as two; drift figure not traceable from the text; larger drifts hidden (A4) | DECISIONS 21:21, 23:50 | High |
| 4 | Row 46 (C2) and line 82 | C2 failed five pass lines, not one (A5) | DECISIONS 21:21; D-1337 | High |
| 5 | Row 44 (restore) | Kept-and-marked replay shows C1 (d) 0.917 above the cloud's 0.833 with "its pass line held"; the final table says "Replay on the items the fix was chosen on, not a bar result" and that the kept entries are unsupported ones, marked. The caveat that the score now counts audit-unsupported entries is missing; "with the restore switch" is never explained | final table row 12 | High |
| 6 | Lines 81 to 82 | Layered update: "Shimmer found none of the negotiation pilot's 12 conflicts. The fix was measured on ... dev36 set (C1)". C1 is the coherent-advice variant, not the conflict fix; the pilot's 12-conflict cause was the position mapping (DECISIONS line 7962) fixed by the position checks (814ce7f8, the "before the fix" arm). "The fix" names two different fixes in one section | DECISIONS 7962; T6 lines 22 to 23 | High |
| 7 | Table order and content | 17 rows in no order (rows 44 to 48 newest first, then causal, then ContraDoc 53, then causal 54 and 55, then the 18 November pilot last); appended in layers on 4 December. Row 54 has no result at all ("no separate result recorded"). Rows 41 and 43 (void steering-subset runs on older code, 55.0 / 52.5 / 90.0 and 0.190 / 55.8 / 81.7) were judged misleading for public pages in #341 (Text 4 finding 5) and still lead the table | ISSUE341 review; git log 26532b98 | Medium |
| 8 | Rows 41, 43 | Garbled cell: "references: reference, not Shimmer (bare local model, cloud model)" | | Low |
| 9 | Rows 44 to 48 | Measures (a), (b), (d), (g), "P26", "dev36", "B1", "C1/C2/C3" are never defined for a reader | | Medium |
| 10 | Lines 21 to 28 | "selected on these test sets": the sets are never named and no figure of the selection is given; "On those sets it is at the bare model's level, not shown above it" reads as if a figure were shown above. Rule 22 also asks that the kept and taken counts go beside every quote-checked figure; T1 rows 50 to 52 give "quote-checked Shimmer 4 right" etc. without them | RULES rule 22 | Medium |
| 11 | Line 30 | Names internal commit 935d6673 as the gated commit; it is not on the public origin (only on backup-private), and the public tag v0.9-preview points at another commit. T4 left "TO_FILL(public commit after the push)" and it was never filled | git branch -r --contains 935d6673; ls-remote origin | Medium |
| 12 | Line 31 | "v1.0-alpha ... is kept as frozen as v1.0-alpha-freeze-f": unclear English; the old tag names (v1.0-alpha) sit beside the new scheme without a line saying that the alpha predates the research preview and is not an alpha of 1.0 | D-1374 | Low |
| 13 | Line 130 | "The review desk was built for v1.0-alpha (the current state of the code, ...)": stale, the alpha is no longer the current state; the public-snapshot sentence (ce8854a) is the one #341 finding 19 said becomes untrue after the push | ISSUE341 Text 1 finding 19 | Medium |
| 14 | Lines 87 to 92 | Coverage refusal and permutation test claims do not match the table or rule 20 (A11) | RULES rule 20 | Medium |
| 15 | Lines 96 to 104 | Phi-4 named as a tuned part of Shimmer; shipped JUDGE has no adapter (A12) | agent_registry.json; final_models.json | Medium |
| 16 | Line 49 | "not measured (the causal calculator's smoke check failed)" with no word that the Shimmer and calculator measurement is planned (D-1370: after Wednesday, with the smoke fault fixed first); rule 20 says "not measured" is never a final outcome | D-1370; rule 20 | Low |
| 17 | Line 53 | "the split made 10 cuts after against 9 before": unclear; the planning fault (no B1 pass) is a fact the reader needs but is told as "this try ran Shimmer only" | final table row 10 | Low |
| 18 | Line 52 | "(2 of 40 calls never ran on the machine and count as wrong)": the set has 20 items; 40 calls are E plus reading calls; unclear to a reader | final table row 11b | Low |
| 19 | Line 78 | Decision id D-842 and "quick subset 0127b080" in public text | | Low |
| 20 | Line 16 | Bullet too long; "its development figures name the commit they were run at" is not natural | | Low |
| 21 | Line 54, 55 | "development step of D-1325 / D-1313": private decision ids as the version label | | Low |
| 22 | Line 132 | "Keyless for local trial only (loopback); a non-local address needs the token." repeats the sentence before it | | Low |

Verdict T1: needs a whole rewrite, not edits. The results section is a stack of dated layers (rows appended on 4 December above and below older rows, a 4 December paragraph appended under a 3 December one, the "12 conflicts" paragraph updated twice), its strongest evidence (the 40-item validation and the untouched items) is missing while void runs lead the table, and three of its summary sentences (cloud gap, blind reading drift, C2 outcome) are wrong or untraceable. The opening, the quote-checked paragraph, the fine-tuning section and "Where to start" can be kept in substance with targeted fixes; the results part should be rebuilt from RESULTS.md and the final table as one current table per task, each figure with version, n, caveat, bare and cloud beside.

### T2 docs/release/drafts/MEDIUM_ARTICLE_DRAFT_20261203.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | Title option 2 | "Values trained into a model weaken under pressure" goes beyond Cho et al. (A7) | MEDIUM_LITERATURE line 73 | High |
| 2 | Section 2 first sentence | "can close this gap" stated as fact (A8) | README line 25 | High |
| 3 | Subtitle, section 3 | "measures what happens under pressure" / "measures behaviour under pressure": no pressure measure exists (A6) | README 146 to 149 | High |
| 4 | Section 4 | Evidence leaves out the 40-item validation and the untouched results (A1, A2); no bare or cloud figure beside C2 and C3 (cloud 0.783 / 0.792 / 0.833, bare (a) 0.350, (d) 0.283); "12 to 17 points" cross-version (A3); C2 understated (A5) | RESULTS.md; final table | High |
| 5 | Section 4, causal bullet | Leaves out the causal rationale fix that went backwards (CLadder E 7 right to 3 right, final table row 11a) while giving fix1 and fix2; selective under D-1400 | final table row 11a | Medium |
| 6 | Section 4, Corr2Cause | "4 right, none wrong and gave no answer on 26": under rule 20 the full-coverage figure is 4 of 30 (0.133); the sentence reads as a strength | RULES rule 20 | Medium |
| 7 | Section 2 bullets | Off-as-shipped advisor features described as how Shimmer works (A9) | T6 lines 22 to 23 | High |
| 8 | Section 6 | Fine-tuning named with no outcome; Phi-4 not tuned as shipped (A12) | final_models.json | Medium |
| 9 | Header lines 3 to 7, slot list | Stale writer notes: "Figures go only into the TO_FILL slots once tonight's measurements are recorded" while the slot list says the slots were filled on 4 December; "Weak beta figures" uses the old release name (A10) | D-1374 | Medium |
| 10 | Sections 1, 5, 8, title | Not written: section 1's paragraph and "why it matters" sentence are brackets, section 5 is a placeholder, section 8 is a bracket, no title chosen, the location of the Cho quote in the paper is still "add it after checking" | D-1343 | High (the text cannot be published as is) |
| 11 | Section 5 bracket | Still calls Cho et al. "the Oxford AAAI-27 paper"; the venue is not confirmed | MEDIUM_LITERATURE line 67 | Medium |
| 12 | Section 3 | Copies T1's coverage and permutation-test claims (A11) | rule 20 | Medium |
| 13 | Section 7 | "Seckin's two hypotheses" then three bullets; the third is not his (D-1340, D-1341 name two) and "Not measured in this release" is the only content | D-1340, D-1341 | Low |
| 14 | Section 4 last bullet | "The full measurement: it has not run yet; it is the work of the beta." The reader is never told the current release is the research preview, so "the beta" has no anchor | D-1374 | Low |

Verdict T2: needs a whole write, not a rewrite of an existing article: it is still a skeleton with writer notes, unfilled sections and an unchosen title. Its frame (problem, thesis, measure) rests on two claims the records do not support (the paper's finding stated too strongly, and a benchmark that "measures behaviour under pressure"), so the frame itself has to be re-cut before the prose is written: Cho et al. as context, use-time oversight as a hypothesis, the benchmark as what it measures today, and the evidence led by the 40-item validation with its caveats.

### T3 docs/release/drafts/LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | Description, sentence 1 | "Values placed in a language model through training can weaken under pressure" overstates Cho et al. (A7) | MEDIUM_LITERATURE line 73 | High |
| 2 | Description, paragraph 2 | Off-as-shipped features stated as fact; "Every piece of advice is tied to a reason and a source" contradicted by the readings (A9) | final table row 1 | High |
| 3 | Evidence paragraph | "the latest versions score 0.56 to 0.73 ..., 12 to 17 points behind a cloud model" is wrong for the latest versions (C3 and C2 are 10 to 23.4 points behind) (A3) | final table row 2 | High |
| 4 | Evidence paragraph | "the causal calculator got 4 right and none wrong" omits the 26 of 30 with no answer; reads as a strength it is not (rule 20 full coverage 0.133) | final table row 6 | High |
| 5 | Evidence paragraph | Omits the 40-item validation and the untouched results (A1, A2), which are the strongest facts for a profile | RESULTS.md | High |
| 6 | Paragraph 3 | "To measure behaviour under pressure, I am building..." (A6) | | High |
| 7 | LoRA line | Fine-tuning claim with no outcome; Phi-4 not tuned as shipped (A12); "consistent with the website's wording" was not rechecked | final_models.json | Medium |
| 8 | Header and slots | "Figures are added only in the TO_FILL slots once tonight's measurements" stale; "Weak beta figures" old name (A10); character count "about 1,640 ... with the slot names as they stand" is stale since the slots were filled | | Low |
| 9 | Evidence paragraph | "The full measurement comes in the beta." No anchor for "beta" on a profile (T2 #14) | D-1374 | Low |
| 10 | Skills table | "Pre-registration" offered as a skill while several reported figures are "fix chosen after results were seen"; acceptable, but the support list should cite the pre-registrations that held, not only the adapter one ruled not valid | D-1172 | Low |

Verdict T3: targeted edits are enough for the frame (title, length, skills), but the evidence paragraph and the opening sentence must be rewritten, and paragraph 2 reworded to say what is built and what is on as shipped. Three of its five factual sentences are wrong or misleading as they stand, so it must not be saved to the profile in this form.

### T4 docs/release/drafts/README_UPDATE_DRAFT.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | Section 1 | "TO_FILL(public commit after the push)" never filled; the README went out with the internal commit only | T1 line 30; ls-remote origin | Medium |
| 2 | Section 3 | Superseded by the README: the README later gained rows the draft does not have (restore, causal rationale, ContraDoc split) and a different paragraph order; the draft and the README now disagree | git log 26532b98 | Medium |
| 3 | Section 3 paragraph | Carries the same "12 to 17" and blind-reading errors as T1 (A3, A4) | | High (if reused) |
| 4 | Section 4 | "Citation line stays: `VERSION` now reads 1.0.0b1." Wrong: VERSION reads 0.9.0 | VERSION; CITATION.cff | Medium |
| 5 | Section 4 | "Fable reads, a non-Fable model fixes": no Fable anywhere since D-1395 | D-1395 | Low |
| 6 | Section 4 first bullet | Quotes a README sentence ("The cause is found and a fix is built") that is no longer in the README; the replacement it gives conflates the conflict fix with C1 (T1 #6) | DECISIONS 7962 | Medium |

Verdict T4: not a public text but a work order, now mostly applied and partly wrong. It needs neither a rewrite nor edits: it should be marked superseded by the D-1400 rewrite so no one applies it again, and its "Sources checked" list for the fine-tuning section (which is good) carried into the writer's brief.

### T5 docs/release/drafts/NARRATIVE_SKELETON_20261203.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | Item 1 | Venue "AAAI-27 AI Alignment Track" and "weakens under in-context pressure" kept above the later citation check in the same file, which corrects both: a layered, self-contradicting file (A7) | T5 line 27; MEDIUM_LITERATURE 67 to 76 | High |
| 2 | Item 2 | "closes this gap" stated as fact (A8) | | High |
| 3 | Item 3 | "measures behaviour under pressure" (A6) | | High |
| 4 | Item 4 | "This evening's dev36 C2, CLadder ... and Corr2Cause results, then the full beta measurement": dated to 3 December; leaves out the 40-item validation (A1) | | Medium |
| 5 | Tone list | "Weak beta figures are not written on public pages" conflicts with D-1400 and uses the old release name (A10) | D-1400; D-1374 | Medium |
| 6 | Medium step | "Fable" not named, fine; but the final update pass rule (D-1350: "only two things change ... No text is rewritten") is overtaken by D-1400, which orders a whole rewrite where layers piled up. The file does not say so | D-1400 | Medium |

Verdict T5: targeted edits, but they change its substance and the operator approved it (D-1342), so the edits go to him as a list: problem item worded inside the paper, thesis as a hypothesis, measure as what the benchmark measures today, evidence updated, and a dated line that D-1400 replaces D-1350's "no rewrite" rule. The structure (problem, thesis, measure, evidence, direction) can stay.

### T6 docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md

| # | Location | Problem | Source | Severity |
|---|---|---|---|---|
| 1 | Measured results, last bullet | "Negotiation pilot kappa, negotiation validation, SciTab larger set: not measured in this release." The negotiation validation was measured (40 items, v2val_1, commit 87541262, RESULTS.md "the one validation reading") and is the main result of the release; it is missing from the note (A1) | RESULTS.md 3 to 89 | High |
| 2 | Measured results, ContraDoc | "A two-pattern fix is built but not yet measured": stale; the split run ran on 6 new documents (12 runs clean, no success figure because no bare-model pass ran) | final table row 10; T1 row 53 | High |
| 3 | Measured results | Leaves out the restore replay (final table row 12), the causal rationale step back (rows 11a, 11b) and the 2x2 test that could not be built (row 13), all of which T1 reports; the two texts disagree on what this release measured | final table | Medium |
| 4 | Measured results, dev36 | "12 to 17 points" (A3); C2 understated (A5); readings mixed (A4): "Before the fix ... in the latest reading: 12, 10, 19, 6. From the reading before it: cloud ... bare ..." | DECISIONS 21:21, 23:50 | High |
| 5 | Measured results, ContraDoc n41 | "the official figures 6, 6 and 8" cited from nowhere public (A13); "n41" inner term | | Medium |
| 6 | Not in this release | "Re-measuring the cloud and bare models on the same items as Shimmer: the beta (#292)". Under the 9 December rename #292 is "After beta", so this line names the wrong release | release_rename_issues_20261209.txt | Medium |
| 7 | Not in this release | "Path-count link suggestion ... planned for 1.0 (#308); its milestone on GitHub was not rechecked for this note": an internal doubt printed in a public note; #308 is not in the rename list, so its release is unconfirmed | release_rename_issues_20261209.txt | Medium |
| 8 | Not in this release | "The live negotiation simulation session: after 9 December, separately.": the date has arrived; internal plan in a public note | D-1353 | Low |
| 9 | Spend | "about 748 USD of the 765 USD ceiling": stale (751.30 at 01:10 on 4 December, final table) and the ceiling no longer exists (D-1384); a spend line is unusual in a public release note | D-1384; final table header | Medium |
| 10 | What is in this release, Which Shimmer | New Shimmer and the coherent variant listed as contents with "None of them met its pass line" but no mention of the quote-checked system's own selection caveat beyond T1 line 24 (rule 22 asks the selection line beside every use) | RULES rule 22 | Low |
| 11 | Release date line | "internally tagged v1.0-beta (1.0.0b1); that tag stays private as record": D-1375 says the tag was renamed locally and in the private backup; the local repository still lists v1.0-beta, v1.0-beta-freeze and v1.0-beta-freeze-2. The note and the record disagree (not a public fact, but the note states it) | git tag --list; D-1375 | Low |
| 12 | Measured results, causal | "E" and "QS" defined; "P26", "(a), (b), (d)", "(g)" not defined | | Low |
| 13 | Opening and Known limits | "The preview is a freeze of the code; the beta measures the finished system on every test" said twice | | Low |
| 14 | Header line 3 | "Status: draft for the operator, filled on 4 December" and "Newest result first" kept above the published-facing text; not removed in a publishable copy | | Low |

Verdict T6: targeted edits for "What is in this release", "Known limits" and "Not in this release" (names, dates, the spend line), but "Measured results" needs to be rewritten whole: it omits the release's one validation result, says that result was not measured, reports the ContraDoc split as unmeasured after it ran, and disagrees with the README on which development steps this release contains.

---

## C. Release-name check (D-1374, D-1393)

- T1: consistent with the new scheme except the legacy tag names (v1.0-alpha, v1.0-alpha-freeze-f) used without a gloss (T1 #12) and the stale "current state" line (T1 #13).
- T2, T3, T5: "Weak beta figures" means research-preview figures (A10); "the beta" used for the next step is correct but unanchored (T2 #14, T3 #9).
- T4: "VERSION now reads 1.0.0b1" (T4 #4).
- T6: #292 under the wrong release (T6 #6); #308 unchecked (T6 #7); #340 and #313 under 1.0 agree with the rename list; #259 under the beta agrees.
- Linked public files: RESULTS.md "measurement of the beta", CHANGELOG.md "moves to 1.0.0b1", projects page "beta version" (A14).

## D. Top ten for the writer

1. Add the 40-item validation measurement (with the D-1248 scoring-step caveat and the share taken from the bare model) to every text; it is missing everywhere but RESULTS and the website (A1, T6 #1).
2. Replace "12 to 17 points behind the cloud" in all four texts; it mixes versions and is wrong for the latest versions (A3, T3 #3).
3. Rebuild the blind-reading paragraph from the three recorded readings, with the real drift figures (A4).
4. State C2's outcome fully: five pass lines failed, not one (A5).
5. Drop "measures behaviour under pressure" and "closes this gap", and word Cho et al. inside the paper (A6, A7, A8).
6. Describe the advisor's position checks and coherent variant as built and off as shipped, not as how Shimmer advises (A9).
7. Rebuild the README results section as one current table (validation, untouched, development), each figure with version, n, caveat, bare and cloud; drop or demote the void steering rows (T1 #1, #7).
8. Fix the release note's Measured results: the validation was measured, the ContraDoc split ran, and the restore and causal rationale steps belong to this release (T6 #1 to #3).
9. Settle the weak-figures rule against D-1400 before any text is written (A10), and say plainly in the fine-tuning text which tuned models ship and with what recorded outcome (A12).
10. Align the linked files and names before the README goes out: RESULTS "of the beta", CHANGELOG "1.0.0b1", the public commit in the status line, #292's release (A14, T1 #11, T6 #6).
