# Issue #341: language review of the public texts, findings (3 December 2026)

Status: findings only. Nothing was changed in any reviewed text. Written for a later pass by another model: each finding gives the place, the problem, the rule, and a replacement that can be pasted. Where a replacement needs a figure or a commit, it is marked [FIGURE: ...] or [CONFIRM: ...] and must be read from the named record, never typed from memory.

## Rules used

- R1, no em dashes anywhere (CLAUDE.md hard rule).
- R2, plain, native English (Turkish where the text is Turkish), reads as a person wrote it, no inflated claims.
- R3, D-1252 (2 December 2026 23:51): public texts lead with Shimmer's strengths (local work with open models, a traceable record, changes verified in Python, Word output with tracked changes, pre-registered measurement discipline, negotiation-specific design); figures stay exact, nothing invented or inflated; limits short, calm, in roadmap language, said once, never in the title or opening; self-belittling repetitions simplified; detail stays in RESULTS and LIMITATIONS.
- R4, D-1243 (2 December 2026 23:32): every result line names the Shimmer version it was taken with: plain Shimmer (frozen e9cccd28), quote-checked Shimmer (commit), or the new Shimmer (commit); RESULTS, the panel table, README and the FOR_SECKIN tables carry that column; no figure is compared across versions; version 1.0 measures the finished Shimmer again on every test in one pass.
- R5, D-1199 (2 December 2026 16:11): the public update at the beta's end (README, site, LinkedIn, Medium) gets its own section on the negotiation benchmark: what it measures (predicting proposals' fate from the history), how it was built (synthetic cards, labelling, blind review), size, measures (M1, M4, M10, budgeted accuracy), the three arms' figures, and honest limits (synthetic data, small set, attempt 4 is the final measure). The draft goes to FOR_SECKIN after attempt 4's result; publishing only on Seckin's word.

Em dash count: zero in both repository drafts and zero on every fetched page (also zero en dashes). R1 has no finding anywhere.

---

## Text 1: docs/loop/stages/drafts/README_PUBLIC_DRAFT_20261203.md

Source: repository file, read in full (155 lines).

Overall: the draft follows D-1252 in its shape (strengths first, limits in one roadmap section). The findings below are a missing section, version labels that are incomplete, limits repeated in several places, and sentences that are too long or use inner terms.

1. Location: whole file, no heading on the negotiation benchmark.
   Problem: the benchmark has no section of its own. It appears as the last strengths bullet ("It is being measured on a benchmark of its own"), three table rows and a comparison table. Nowhere does the text say what the benchmark measures.
   Rule: R5.
   Suggested replacement: add a section after "First results", for example:
   "## The negotiation benchmark
   Shimmer has its own benchmark for drafts that go through several rounds. It measures one thing: given the history of a negotiation, can a system predict what happens to each proposal in the next round? Items are built from synthetic cards written by a program, labelled by two models of different families and reviewed blind. [FIGURE: size, the measures M1, M4, M10 and budgeted accuracy with one line each, and the three arms' figures, each with its Shimmer version, from the attempt 4 score report and docs/RESULTS.md]. The items are synthetic and the set is small."
   Move the "Beside a large cloud model" table and its paragraph into this section. Do not fill any figure before attempt 4's result is read and released by the lead (D-1199, D-1248).

2. Location: "Which Shimmer", bullet "**Plain Shimmer**: the review pipeline alone, kept as a frozen".
   Problem: the frozen commit is not named here; e9cccd28 first appears 50 lines later inside a parenthesis.
   Rule: R4.
   Suggested replacement: "**Plain Shimmer** (frozen at commit e9cccd28): the review pipeline alone, kept as a baseline for reproducing earlier figures."

3. Location: "Which Shimmer", bullets "**Quote-checked Shimmer** (from 2 December 2026)" and "**New Shimmer**".
   Problem: D-1243 asks for a commit beside both names. Neither has one. The README reports no figure for either version yet, so this becomes binding the moment one is added.
   Rule: R4.
   Suggested replacement: add "(commit [CONFIRM: quote-checked Shimmer's commit, from docs/RESULTS.md version column])" and "(commit [CONFIRM: the new Shimmer's commit; D-1258 names att3-position-checks 814ce7f8 for the dev36 re-run])".

4. Location: "First results", sentence "Version: plain Shimmer, alpha code (every untouched-item figure".
   Problem: "alpha code" is not a commit, and the two tables have no version column, which D-1243 asks of the README by name.
   Rule: R4.
   Suggested replacement: either add a last column "Version" to both tables with "plain Shimmer, [CONFIRM: alpha commit from docs/RESULTS.md]" in every row, or keep the sentence and write it as "Every figure in this section and in the cloud comparison below was taken with plain Shimmer at commit [CONFIRM]." The column is the safer reading of the decision.

5. Location: "Development figures", phrase "the conflict measure rose from 0.419 to 0.629".
   Problem: two figures set side by side as a gain. They are allowed together only if both carry the same version label. docs/RESULTS.md line 56 labels the later one "plain Shimmer, saved answers re-scored with the Python step on 18 November (commit not named in the public record)".
   Rule: R4.
   Suggested replacement: [CONFIRM: both ends are plain Shimmer]. If yes, say so in the sentence: "within plain Shimmer, the conflict measure rose from 0.419 to 0.629". If not, give the two figures in separate sentences with their own labels and drop "rose" and "a paired gain".

6. Location: "New Shimmer: quote-checked Shimmer with the fixes now in progress" and, in the roadmap, "Next, the new Shimmer's fixes are coded and checked".
   Problem: may be out of date. D-1258 (3 December 00:29) records the fix as approved by both reviews and merged, with its switch off as shipped. "are coded and checked" also reads as either done or planned.
   Rule: R3 (figures and facts exact), R2.
   Suggested replacement: [CONFIRM the state at push time]. If merged: "**New Shimmer**: quote-checked Shimmer with the negotiation advisor's fixes (...), built and switched off until measured." Roadmap: "Next, the work not yet measured runs with the new Shimmer, and version 1.0 measures everything again in one pass."

7. Location: opening paragraph, "It runs on open-weight models, on a rented".
   Problem: one 45-word sentence carrying four claims; the phrase "on open-weight models, on a rented GPU or your own machine" is then repeated word for word in the first bullet.
   Rule: R2.
   Suggested replacement: "It runs on open-weight models, on a rented GPU or your own machine. Every figure it can check, it checks in plain code. Proposed changes come back as a Word file with tracked changes, each one cited, for a person to accept or reject." In the first bullet, start with "No provider is needed: every measured run so far used a rented GPU." and drop the repeated phrase.

8. Location: first bullet, "(Drafting under the Cloud profile uses a provider model.)".
   Problem: sits under the bold claim "no provider needed" and partly takes it back; "wherever the run executes" is not natural English.
   Rule: R2, R3.
   Suggested replacement: bold text "**Open-weight models; review needs no provider.**"; "wherever the run takes place"; last sentence "Only drafting under the Cloud profile calls a provider model."

9. Location: "Measurement discipline", "(one SciTab set kept a loosened rule, noted beside".
   Problem: "kept a loosened rule" is unclear, and the same limit is stated again, clearly, in the SciTab row of the table.
   Rule: R3 (limits said once), R2.
   Suggested replacement: delete the parenthesis from the bullet; keep the table cell as the one place.

10. Location: "Built for negotiation", "so far they were tried only on practice items".
    Problem: a limit inside the strengths list.
    Rule: R3.
    Suggested replacement: bullet ends "The operator can add red lines of their own." Add to the roadmap section: "Operator red lines have so far been tried on practice items only."

11. Location: "Quote-checked Shimmer" bullet, "for now the two parts are combined after both".
    Problem: a 110-word bullet; the sentence about combining is hard to follow, and "at the bare model's level, and some of its answers are the bare model's" says one thing twice. The disclosure itself must stay (QUOTE-CHECKED-A: selected on these test sets, after their results were seen).
    Rule: R2, R3 (self-belittling repetition).
    Suggested replacement: "... One setting chooses it (`system` in `config/shimmer_system.json`). For now the two parts are combined after both have run, so a single review from the launcher or the desk gives the pipeline part only; combining inside a run stays off until the operator approves an amendment. It was chosen on test sets whose results had already been seen, where it scores level with the bare model. It will be confirmed on items not used yet."

12. Location: "the bare open model's answer" (Which Shimmer) and "(Qwen2.5-7B-Instruct, the open model Shimmer builds on".
    Problem: "bare model" is used four times before it is explained, in the last sentence of the comparison paragraph.
    Rule: R2.
    Suggested replacement: at first use write "the bare model (Qwen2.5-7B-Instruct, the open model Shimmer builds on, asked directly)" and delete the later parenthesis.

13. Location: table rows "0.955 (range 0.924 to 0.980, p 0.0001)" and "1.0, with 2.5 percent of pieces dropped".
    Problem: the first two rows say "accuracy"; these two give a bare number with no metric name. "pieces" is an inner term. "range" is never explained (the site calls the same thing a 95 percent interval).
    Rule: R3 (figures exact), R2.
    Suggested replacement: "[CONFIRM: metric name from docs/RESULTS.md] 0.955 (...)"; "1.0, with 2.5 percent of advice entries dropped"; add one line under the table: "Range: the 95 percent interval [CONFIRM from docs/RESULTS.md]."

14. Location: three places: "Both measures score a prediction of what the parties did next", "are not yet distinguishable from chance", and "The negotiation scorer will also score the reasoning".
    Problem: the same limit of the two measures is told three times in three sections. The bare model's missing answers are also told twice (table cell "left 120 of 197 without an answer" and the paragraph's last sentence).
    Rule: R3 (said once).
    Suggested replacement: keep the explanation once, in the roadmap: "The two measures 'open point' and 'advice matches the next round' score a prediction of what the parties did next, not the quality of the advice, and are not yet distinguishable from chance (p 0.753 and p 0.938 on the 31 items [CONFIRM against docs/RESULTS.md])." After the comparison table keep only "The ranges overlap, so there is no measurable difference between the two." Delete the last sentence about the bare model there. "Future directions" keeps its paragraph, which is a plan, not a limit.

15. Location: "Development figures", the sentence from "On development material" to "none of the 12 conflicts found".
    Problem: one sentence of about 110 words with nested parentheses; "decided by silence" is an inner term.
    Rule: R2.
    Suggested replacement: three short sentences, one per task. For ContraDoc: "On 15 ContraDoc documents, contradiction F1 was 0.615 (precision 0.667, recall 0.571). In 9 of the 15 Shimmer raised no finding, which the scorer counts as 'no contradiction'; on the documents the model itself decided, accuracy is 0.267." Then SciTab, then negotiation, figures unchanged.

16. Location: "Version 1.0 measures the finished system again on every test" and "version 1.0 measures everything again in one pass".
    Problem: the same statement twice (end of "Which Shimmer", middle of the roadmap); present tense for a plan.
    Rule: R3, R2.
    Suggested replacement: keep it once, in "Which Shimmer": "Version 1.0 will measure the finished system again on every test, in one pass." Remove the clause from the roadmap.

17. Location: roadmap, "An installation has one operator".
    Problem: reads as a fact about ownership, not a limit.
    Rule: R2.
    Suggested replacement: "Each installation serves a single operator for now."

18. Location: "Future directions", "its sample outputs follow with the new Shimmer" and "version 1.0 plans a graph".
    Problem: unnatural English.
    Rule: R2.
    Suggested replacement: "sample outputs will be published with the new Shimmer"; "a graph of entities and events that grows as documents arrive is planned for version 1.0, measured with the graph on and off".

19. Location: "How to start", desk bullet, "The alpha snapshot, public commit ce8854a on main, stays".
    Problem: a 90-word bullet mixing a link, release tags and a security warning. The sentence about ce8854a becomes untrue once the full current state is pushed to the public repository (D-1252 point 1).
    Rule: R2, R3 (facts exact).
    Suggested replacement: bullet: "The review desk, one plain page for a single review: [guide], [Turkish guide]. English by default, Turkish selectable on the page." Then a separate line: "Keyless local mode, the desktop starter's default, is for local trial only: any program or user on this computer can reach every protected route. Other computers are refused, and a non-local address needs the token." Delete the snapshot and tag sentence or replace it with [CONFIRM: the public commit at push time].

20. Location: section heading "First results" and sentence "On 21 November 2026 Shimmer was scored for the first time".
    Problem: none of substance; "untouched items" is defined well here. Note only that the website still calls its figures "development figures" (see Text 3).
    Rule: none. No change.

---

## Text 2: docs/release/drafts/RELEASE_NOTE_v1.0-beta_DRAFT.md

Source: repository file, read in full (97 lines). It is a working draft with [FIGURE] and [CONFIRM] blanks; findings concern the text that would be published.

1. Location: "Like the alpha, it is the state of the code".
   Problem: the opening section tells the reader what the release failed to reach before it says what Shimmer does.
   Rule: R3 (limits never in the opening; self-belittling).
   Suggested replacement: open "What this is" with the README's first two sentences, then: "v1.0-beta follows v1.0-alpha (22 November 2026) and comes before v1.0." Move the freeze sentence to "Known limits" as "The beta is a freeze of the code; version 1.0 measures the finished system on every test."

2. Location: "Shimmer is a standalone document-review system: agents governed by".
   Problem: inner vocabulary in a public text ("append-only constitution", "declared conventions", "LAW-IV"). It does not match the README's plain description and leaves out negotiation.
   Rule: R2, R3.
   Suggested replacement: "Shimmer reviews documents against rules that a person writes down, and advises on drafts across the rounds of a negotiation. Code decides whatever it can compute; what a model wrote is shown and marked as not checked. Privacy outranks every other rule."

3. Location: "What is in this release", whole list.
   Problem: out of date relative to the README draft. Quote-checked Shimmer (2 December) and the new Shimmer are not mentioned, though they are the main change since the alpha. D-1243 point 1 (tests already measured are not measured again in the beta) also makes several "Measurement and sets" lines stale.
   Rule: R4, R3 (facts exact).
   Suggested replacement: add a first group "Which Shimmer" with the three version lines of the README, and [CONFIRM: each line under "Measurement and sets" against D-1243 and the milestone state].

4. Location: "### Measured results", every bullet.
   Problem: no bullet names a Shimmer version.
   Rule: R4.
   Suggested replacement: end every bullet with "Version: [CONFIRM: plain Shimmer e9cccd28, quote-checked Shimmer (commit) or new Shimmer (commit)]".

5. Location: "Untouched-item results of the alpha, for comparison".
   Problem: "for comparison" invites a comparison across versions.
   Rule: R4.
   Suggested replacement: "Untouched-item results of the alpha (plain Shimmer), listed apart and not compared with the beta figures: [FIGURE ...]".

6. Location: "Negotiation" group and "Measured results".
   Problem: no section or pointer on the negotiation benchmark and what it measures.
   Rule: R5.
   Suggested replacement: one line under "Negotiation": "The negotiation benchmark measures whether a system can predict, from the history, what happens to each proposal in the next round; see the README section 'The negotiation benchmark'."

7. Location: "Language review of README, website, LinkedIn and Medium", "Set production with almost no Claude usage", "Freeze, general check and re-seal, twice".
   Problem: internal process items in a public note; "Claude usage" and "re-seal" mean nothing to an outside reader.
   Rule: R2.
   Suggested replacement: delete the first; "Test sets are now produced with an open model on a rented machine (#320)"; "Two code freezes with a full check during the beta (#332)".

8. Location: "Launch and storage tooling (serves the operator; does not change".
   Problem: three bullets of inner detail ("hand launch", "archive closure proof", "generation attempt 2", "hard-link count fix").
   Rule: R2.
   Suggested replacement: one line: "Fixes to the tools that start and clean up rented machines (#327, #339, #328, #343); review output is unchanged."

9. Location: "A reading check and an oddity alarm for the negotiation".
   Problem: "oddity alarm" is not English a reader would know.
   Rule: R2.
   Suggested replacement: "A check that the scorer reads a known sample correctly, and a warning when too many answers go unread (#326)".

10. Location: "The 0.60 kappa bar is not lowered; it is read".
    Problem: "kappa" is unexplained and can be confused with the 0.60 bars for open point and advice, which were retired on 26 November.
    Rule: R2, R3.
    Suggested replacement: "The 0.60 bar for agreement between labellers (kappa) is unchanged; it is read on the 24-item pilot, a small sample." [CONFIRM: sizes still hold after D-1243.]

11. Location: "negotiation validation 40 items ... (BETA_PREREG section 9, D-1090)" and "M1, M1m and conflict F1".
    Problem: decision ids, a private file name and measure codes in public text.
    Rule: R2.
    Suggested replacement: remove "(BETA_PREREG section 9, D-1090)" in both places; name measures in words as the README does ("conflict with the advised party's position", "open point", "advice matches the next round").

12. Location: "Figures on exposed development material do not show accuracy".
    Problem: "exposed" is inner vocabulary; the README says "seen" and "untouched".
    Rule: R2.
    Suggested replacement: "Figures on material seen during development do not show accuracy on unseen documents."

13. Location: "macro-F1 with 95% CI" against the README's "range".
    Problem: two names for one thing across the public texts.
    Rule: R2.
    Suggested replacement: use the README's wording everywhere once finding 13 of Text 1 is settled.

14. Location: "See README Limitations" and "the README Results section".
    Problem: the README draft has no sections with those names; they are "Roadmap and current limits" and "First results".
    Rule: R3 (facts exact).
    Suggested replacement: use the draft's headings.

15. Location: "A refused table extraction" (appears under "What is in this release" and "Not in this release").
    Problem: the same item on both lists; "Final wording pending" twice.
    Rule: R3 (said once).
    Suggested replacement: keep it on one list after the operator's [CONFIRM]; delete "Final wording pending".

16. Location: "### Known limits", "negotiation validated on synthetic and public items only, on small sets".
    Problem: fine in tone; make sure the same limit is not repeated under "Measured results" once the blanks are filled.
    Rule: R3. No change now.

17. Location: "The measured schedule needs `--execution-topology report_optimized`".
    Problem: "measured schedule" is unclear, and the line may be stale.
    Rule: R2.
    Suggested replacement: "[CONFIRM still true] To reproduce the measured runs, pass `--execution-topology report_optimized` with a topology config; the default is `reference_serial`."

---

## Text 3: https://seckinozbek.com (home page, English)

Fetched: yes. No em dashes. Shimmer appears in one paragraph under "Work 2026 onward".

1. Location: "Version 1 is public."
   Problem: not accurate. The public code is the alpha snapshot; docs/RESULTS.md says "Version 1.0 is not released yet".
   Rule: R3 (nothing inflated).
   Suggested replacement: "An alpha version is public on GitHub."

2. Location: "Its first results on development material, weak ones included".
   Problem: out of date (untouched-item results exist since 21 November) and leads with weakness.
   Rule: R3.
   Suggested replacement: "Its first results on items it had never seen are on the projects page."

3. Location: "The final test set has not been run yet."
   Problem: a limit in the opening summary; the same sentence appears twice more on the projects page.
   Rule: R3 (limits once, never in the opening).
   Suggested replacement: delete here; the projects page says it once.

4. Location: "is a multi-agent system that reviews regulated documents and proposes".
   Problem: the summary names none of the strengths D-1252 lists and leaves out negotiation.
   Rule: R3.
   Suggested replacement: "Project Shimmer reviews documents against rules that a person writes down and advises on negotiation drafts. It runs on open-weight models, checks every figure it can in plain code, and returns proposed changes as a Word file with tracked changes for a person to accept or reject. Several agents on different model families check each other under a written constitution."

5. Location: "A causal-inference-based extension of Shimmer tests whether".
   Problem: clumsy compound.
   Rule: R2.
   Suggested replacement: "A causal-inference extension of Shimmer tests whether ..."

## Text 4: https://seckinozbek.com/projects (English)

Fetched: yes. No em dashes. Sections "Document review: Project Shimmer", "First results: Shimmer, development figures", "Causal audit: Shimmer extension".

1. Location: "Version 1 was published on GitHub."
   Problem: as Text 3 finding 1.
   Rule: R3.
   Suggested replacement: "An alpha version is on GitHub."

2. Location: "come within 5 points of a cloud reference model".
   Problem: out of date. The cloud target was changed to 10 points on 20 November 2026 (stated on the project's own progress page).
   Rule: R3 (figures exact).
   Suggested replacement: "come within 10 points of a cloud reference model".

3. Location: section "First results: Shimmer, development figures", all six paragraphs.
   Problem: the section predates the 21 November untouched-item results and the three Shimmer versions. No figure names a version. It says three times across the site that the final test set has not been run, and uses self-belittling lines ("the weak results matter as much as the good ones", "The weak point is plain", "well short of both bars", "nothing here shows how Shimmer does on documents it has never seen").
   Rule: R3, R4.
   Suggested replacement: replace the section with the README draft's "First results" (the untouched-item table, the cloud comparison, one short development paragraph), every figure labelled "plain Shimmer", and one calm closing line: "The final test set is still to be run; version 1.0 will measure the finished system on every test in one pass."

4. Location: "the new system raised the main conflict measure".
   Problem: "new system" now collides with "the new Shimmer", a different version. Beside it stand the bare model's 0.217 (older saved answers) and the cloud model's 0.648 (14 of the 18 items): figures from different code and item sets set side by side.
   Rule: R4.
   Suggested replacement: "Within plain Shimmer, the conflict measure rose from 0.419 to 0.629 on 18 development items [CONFIRM as in Text 1 finding 5]." Drop the bare and cloud figures here; docs/RESULTS.md holds them with their conditions.

5. Location: "Shimmer scored 55.0 percent accuracy. The same local model" and "older code left every claim undecided (0.190)".
   Problem: runs the page itself says do not count are compared with the bare and cloud models; scales are mixed (0.190 beside 55.8 and 81.7).
   Rule: R4, R3.
   Suggested replacement: delete both steering-subset passages from the site; they stay in docs/RESULTS.md.

6. Location: "both short of the 0.60 bar" and "stance-against-outcome".
   Problem: the 0.60 bar for these two measures was retired on 26 November; the measure is called "advice matches the next round" in the README.
   Rule: R3.
   Suggested replacement: use the README's names and its untouched figures (0.393 and 0.299 on 31 items, plain Shimmer); no mention of the retired bar.

7. Location: "It has not been measured yet." (end of the conflict paragraph).
   Problem: out of date. The conflict measure was read on 31 untouched synthetic items (0.955, plain Shimmer).
   Rule: R3.
   Suggested replacement: delete the paragraph from "The weak point is plain" to the end; the README table carries the current figure.

8. Location: "In the negotiation benchmark, correct answers come from the real next".
   Problem: the benchmark has a paragraph but no heading of its own and never says what it measures; "Local open-weight results are the ones that count" is unclear; "the real next round wherever possible" can mislead, since the scored untouched items are synthetic.
   Rule: R5, R3.
   Suggested replacement: a section "Negotiation benchmark" with the text proposed in Text 1 finding 1, shortened, ending "Every measured attempt is charted on the public progress page."

9. Location: "It runs on local open-weight models or cloud backends, in English and Turkish."
   Problem: vague against the README (review runs on open-weight models; only drafting under the Cloud profile uses a provider; the findings summary and negotiation draft can be written in Turkish). The strengths list of D-1252 is missing from the intro (Python verification, Word tracked changes, the record).
   Rule: R3.
   Suggested replacement: "It runs on open-weight models, on a rented GPU or your own machine. Sums, bands and changes from an earlier version are computed in code, and proposed changes come back as a Word file with tracked changes. Summaries can also be written in Turkish."

10. Location: "What comes next. The final test set is read once".
    Problem: out of date ("every figure here is a development figure" is no longer true) and the third statement of the same limit.
    Rule: R3.
    Suggested replacement: the closing line given in finding 3.

11. Location: "On its first run, the system spotted a deliberately flawed design".
    Problem: a success claim from a single run, with no figure, date or version; the project's progress page now describes the causal probe as CLadder and Corr2Cause, "an indicator, not a Shimmer benchmark", not yet measured.
    Rule: R3 (nothing inflated), R4.
    Suggested replacement: "[CONFIRM against the causal prereg] In a first trial it flagged a planted weak instrument in one synthetic design. It is now being measured on two public sets, CLadder and Corr2Cause, as an indicator."

## Text 5: https://seckinozbek.com/research and /writing (English)

Fetched: yes, both. No em dashes. /collaborate fetched: no mention of Shimmer.

1. Location (/research): "turns the same audit into a measurable benchmark for frontier models".
   Problem: "measurable benchmark" claims more than the record; the probe is called an indicator and has no result yet.
   Rule: R3.
   Suggested replacement: "a proof of concept that asks the same audit of frontier models and scores the answers".

2. Location (/writing): "\"Who Checks the Checker\" argues that when a person signs off".
   Problem: none in language. The link goes to the Medium profile, not to the essay; the essay could not be fetched (see Text 8).
   Rule: none. Suggest linking the essay itself.

## Text 6: https://seckinozbek.com/tr/ and /tr/projeler (Turkish)

Fetched: yes, both; also /tr/arastirma and /tr/yazilar (fetched), /tr/is-birligi (fetched, no mention of Shimmer). No em dashes. The Turkish reads as written by a native speaker; the findings mirror the English ones.

1. Location (/tr/): "İlk sürüm herkese açık."
   Problem: as Text 3 finding 1.
   Rule: R3.
   Suggested replacement: "Alfa sürümü GitHub'da herkese açık."

2. Location (/tr/): "Geliştirme malzemesindeki ilk sonuçlarını, zayıf olanlarla birlikte" and "Son test seti henüz çalıştırılmadı."
   Problem: as Text 3 findings 2 and 3.
   Rule: R3.
   Suggested replacement: "Daha önce hiç görmediği maddelerdeki ilk sonuçları projeler sayfasında." Delete the second sentence here.

3. Location (/tr/): "Project Shimmer, düzenlemeye tabi belgeleri inceleyen çok ajanlı bir sistem."
   Problem: as Text 3 finding 4.
   Rule: R3.
   Suggested replacement: "Project Shimmer, belgeleri bir insanın yazdığı kurallara göre inceliyor ve müzakere taslakları için tavsiye veriyor. Açık ağırlıklı modellerle çalışıyor, hesaplayabildiği her rakamı kodla denetliyor ve önerdiği değişiklikleri, kabul ya da ret kararını bir insanın vermesi için, değişiklikleri izlenen bir Word dosyası olarak sunuyor."

4. Location (/tr/projeler): "İlk sürüm GitHub'da yayımlandı."
   Problem and rule: as finding 1. Replacement: "Alfa sürümü GitHub'da."

5. Location (/tr/projeler): "bir bulut referans modelinin en fazla 5 puan gerisinde".
   Problem: out of date (10 since 20 November).
   Rule: R3.
   Suggested replacement: "en fazla 10 puan gerisinde".

6. Location (/tr/projeler): section "İlk sonuçlar: Shimmer, geliştirme rakamları", all paragraphs.
   Problem: as Text 4 finding 3 (no version labels, predates the untouched results, "zayıf sonuçlar da iyi sonuçlar kadar önemli", "Zayıf nokta açık", "İki eşiğin de çok gerisinde", the final-test sentence repeated).
   Rule: R3, R4.
   Suggested replacement: a Turkish rendering of the README draft's "First results", each figure marked "yalın Shimmer" [CONFIRM the Turkish names of the three versions with the operator], closing with "Son test seti henüz çalıştırılmadı; 1.0 sürümünde bitmiş sistem bütün testlerde tek seferde yeniden ölçülecek."

7. Location (/tr/projeler): "yeni sistem ana çatışma ölçüsünü ... 0,419'dan 0,629'a çıkardı" and the bare and cloud figures after it.
   Problem and rule: as Text 4 finding 4 (R4).
   Suggested replacement: "Yalın Shimmer'da çatışma ölçüsü 18 geliştirme maddesinde 0,419'dan 0,629'a çıktı [CONFIRM]." Drop "tek başına modelin daha önceki cevapları 0,217" and "Bulut modeli ... 0,648".

8. Location (/tr/projeler): "yüzde 55,0 doğruluk aldı" passage and "eski kod hiçbir iddiada karar vermedi (0,190)".
   Problem and rule: as Text 4 finding 5. Delete both passages.

9. Location (/tr/projeler): "İkisi de 0,60 eşiğinin altında." and "Henüz ölçülmedi."
   Problem and rule: as Text 4 findings 6 and 7. Delete; use the current figures.

10. Location (/tr/projeler): "Müzakere benchmark'ında doğru cevaplar mümkün olan her yerde".
    Problem: as Text 4 finding 8; no own heading, no statement of what is measured; "Geçerli sayılan sonuçlar yerel açık ağırlıklı modellerin sonuçları" is unclear.
    Rule: R5.
    Suggested replacement: heading "Müzakere benchmark'ı" and opening sentence "Tek bir şeyi ölçüyor: bir sistem, müzakerenin geçmişine bakarak her önerinin bir sonraki turda başına ne geleceğini öngörebiliyor mu?" followed by how it was built, size, measures and limits as in Text 1 finding 1.

11. Location (/tr/projeler): "Yerel açık ağırlıklı modellerle ya da bulutta, Türkçe ve İngilizce çalışıyor."
    Problem and rule: as Text 4 finding 9.
    Suggested replacement: "Açık ağırlıklı modellerle, kiralık bir GPU'da ya da kendi makinenizde çalışıyor. Toplamları, aralıkları ve önceki sürüme göre değişiklikleri kod hesaplıyor; önerilen değişiklikler, değişiklikleri izlenen bir Word dosyası olarak geliyor. Özetler Türkçe de yazılabiliyor."

12. Location (/tr/projeler): "İlk çalıştırmada sistem, bilerek kusurlu kurulmuş bir tasarımı tespit etti".
    Problem and rule: as Text 4 finding 11.
    Suggested replacement: "[CONFIRM] İlk denemede, sentetik bir tasarıma yerleştirilmiş zayıf bir araç değişkeni yakaladı. Şimdi iki açık veri setinde (CLadder, Corr2Cause) gösterge olarak ölçülüyor."

13. Location (/tr/arastirma): "ölçülebilir bir benchmark'a çeviren bir kavram kanıtı".
    Problem and rule: as Text 5 finding 1.
    Suggested replacement: "aynı denetimi öncü modellere yaptırıp cevapları puanlayan bir kavram kanıtı".

14. Location (/tr/projeler, several): "Sırada ne var. Son test seti ... yalnızca bir kez okunacak."
    Problem and rule: as Text 4 finding 10. Replace with the closing line in finding 6.

## Text 7: https://seckinozbek1.github.io/project-shimmer-deployment/progress/ (linked from /projects)

Fetched: yes (first 19,000 characters of about 56,000 read closely; the rest is tool-written tables). No em dashes.

1. Location: "It is not a finished release, and it fell short of its targets."
   Problem: self-belittling line in the page's opening section, followed at once by "The final test set has not been run yet."
   Rule: R3.
   Suggested replacement: "Alpha is the code as frozen on 22 November 2026. Version 1.0 will measure the finished system on every test."

2. Location: heading "Current state (alpha, 22 November 2026)".
   Problem: out of date; the page knows nothing of quote-checked Shimmer or the new Shimmer.
   Rule: R4, R3.
   Suggested replacement: regenerate the hand-written section from the README draft at push time, with the "Which Shimmer" block.

3. Location: every table, row labels "system" and "earlier system".
   Problem: no version names; "earlier system" and "system" sit in one table.
   Rule: R4.
   Suggested replacement: a "Version" column with "plain Shimmer [commit]" in each row; split rows of different versions into separate tables.

4. Location: "the ranges overlap, so the two are about equal".
   Problem: the README draft says "no measurable difference between the two"; one wording should hold everywhere.
   Rule: R2.
   Suggested replacement: the README's wording.

5. Location: "(D-709, not reached; retired on 26 November 2026, now an indicator)", also D-842, D-S99, D-458, D-388.
   Problem: private decision ids in public text, repeated in four cells.
   Rule: R2, R3 (said once).
   Suggested replacement: say once under the table: "The 0.60 mark for open point and advice matches the next round was retired on 26 November 2026; both are indicators now." Remove the ids.

6. Location: "The beta will make the benchmark more reasonable, and it will review".
   Problem: vague and unnatural.
   Rule: R2.
   Suggested replacement: "New targets will be written before any new run."

7. Location: "We wrote the marks before we looked at any score".
   Problem: the site speaks as "I", the README in the passive, this page as "we".
   Rule: R2.
   Suggested replacement: use the README's voice ("The pass marks were written down before any score was read").

8. Location: table "Model-backed roles", rows of "not recorded" repeated across 12 columns.
   Problem: reads as raw tool output, not as something a person wrote.
   Rule: R2.
   Suggested replacement: show the table only for roles that have a row; one sentence for the rest ("No other role has a scoreboard row yet.").

## Text 8: pages that could not be fetched

- https://medium.com/@seckinozbek (linked from the home, projects and writing pages; the "Who Checks the Checker" essay sits behind it): not fetched, HTTP 403 on both attempts. The essay's own URL is not on the site, so it was not tried. Not reviewed.
- https://linkedin.com/in/seckinozbek (footer link): not fetched, the server returned a browser check page. No link to a single LinkedIn post about Shimmer exists on the site. Not reviewed.
- https://github.com/seckinozbek1/project-shimmer-deployment (linked from the site): not fetched on purpose; its README is the text the draft in Text 1 replaces.

For Medium and LinkedIn the same rules apply when the texts are at hand: R1, R3 findings 1 to 4 of Text 3 (alpha, not "Version 1"; strengths first; the final-test limit once), R4 on every figure, R5 as its own heading.

---

## Facts on the website that look out of date against the README draft

1. "Version 1 is public" / "Version 1 was published on GitHub" (EN and TR): the public code is the alpha; version 1.0 is not released.
2. Cloud target "within 5 points" (EN and TR projects pages): 10 points since 20 November 2026.
3. "First results ... development figures", "every figure here is a development figure", "nothing here shows how Shimmer does on documents it has never seen": untouched-item results were read on 21 November 2026 (ContraDoc 0.875 on 8 documents, SciTab 0.846 on 13 answered of 15, negotiation conflict 0.955 on 31 synthetic items) and are missing from the site.
4. "It has not been measured yet" and "fresh sets of 24 and 40 items" for the new conflict question: the conflict measure has an untouched figure.
5. "both short of the 0.60 bar": that bar was retired for open point and advice matches the next round on 26 November 2026.
6. No mention anywhere on the site of the three versions (plain Shimmer, quote-checked Shimmer from 2 December, the new Shimmer); "the new system" on the projects page means something else.
7. The cloud comparison on the same 20 untouched items (0.407 against 0.381, 0.330 against 0.295, no measurable difference) is missing; the site instead shows older, unequal comparisons (55.0 against 52.5 and 90.0; 0.190 against 55.8 and 81.7; 0.629 against 0.217 and 0.648).
8. ContraDoc on 15 seen documents: the projects page says accuracy 0.667 (0.267 on decided items), the progress page says 0.533 for "15 documents, seen". [CONFIRM which 15-document set each refers to; one of the pages needs its set named.]
9. Strengths the README leads with are absent from the site: Word output with tracked changes, verification in Python, the saved record of every model call, the measurement rules.
10. The causal extension is described as planted flaws in synthetic designs with a first-run success; the progress page lists the causal probe as CLadder and Corr2Cause, an indicator, not yet measured.
11. The progress page's hand-written section is dated 22 November 2026 and says the public code is commit ce8854a; this changes with the push planned under D-1252.
12. The negotiation benchmark has no heading of its own on any page and no statement of what it measures (D-1199).
