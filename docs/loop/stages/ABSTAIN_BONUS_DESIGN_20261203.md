# Justified abstention bonus for v1.0: design (revision 2)

Planner (Fable), 2026-12-03, on Seckin's decision of 14:07 (G-20261203-1408, D-1310). Revision 2 applies the twelve fixes of the two blind Opus checks (both "go with fixes"); the change list is in section 11. Read-only on the repository; nothing here is built yet. No key, role folder or reply text was opened. Paths are relative to the repository root.

## 1. What is decided

1. When an arm does not answer, it writes a reason a person can follow. An abstention with no reason can never earn the bonus.
2. A justified abstention earns a separate figure, the justified abstention bonus, printed beside each benchmark's own score and never inside it. The benchmark score keeps rule 20: no answer is wrong (docs/loop/RULES_20261201.md:31). Rule 21's figures are unchanged and stay beside it (RULES_20261201.md:33 to :42).
3. "Justified" is judged by two blind Fable readers with one frozen instruction file for every arm (rules 29 and 30, RULES_20261201.md:59 and :61), after one symmetric Python screen that removes abstentions on items shown to be answerable.
4. Abstaining on an answerable item earns nothing and is reported as over-caution.
5. Bonuses are compared only between arms on the same set, never across sets, and never with a published figure.
6. All of it is pre-registered before any 1.0 run, as a dated addition to each 1.0 pre-registration.

Proposed as rule 31 (text in section 9), with a cross-reference added to rule 20 and one row in the rule to code map, in the same commit (RULES_20261201.md:80).

## 2. Outcomes, the exact A label per set, and the split of A

Rule 21's four outcomes stay: C, W, A (a declared not-sure form only), F (budgeted_score.py:12 to :19; NOT_SURE_FORMS at :74, version at :73). `benchmark/baselines/budgeted_score.py` is not edited (pinned at a668d50f, CAUSAL_LOCAL_ARMS_PREREG_20261202.md:163).

What is A and what is F, per set, by class and basis and never by the label string alone:

| Set | A (deliberate abstention) | F (never an abstention) | An answer, not A |
|---|---|---|---|
| CLadder, Corr2Cause, bare model | label `undecided`: class UNDECIDED with basis b1_label (causal_score_rows.py:248 to :249) | a reply at its allowance (:246); class ABSTAIN from a parse failure (mapping.py:1045 to :1054; causal_score_rows.py:250 to :251) | yes, no; valid, invalid |
| CLadder, Corr2Cause, engine alone | basis fields_refused, parsed fields (causal_score_rows.py:258 to :259) | unparsed or no reply (:260 to :261), at allowance (:256) | computed yes or no |
| ContraDoc | label `undecided`. Path: the bare model's label maps to class UNDECIDED through the set's `b1_labels` (mapping.py:250, :1051); ContraDoc has no undecided gold label, so `Spec.label` writes the string ABSTAIN for it (mapping.py:41 to :43, :255 to :259). The rows adapter must therefore read class UNDECIDED (basis b1_label, or the pipeline's basis refusal, mapping.py:812 and :818) as A | class ABSTAIN with basis run_failure (mapping.py:780), item_calls_failed (mapping.py:822) or b1_parse_failure (mapping.py:1049, :1053) | contradictory, not_contradictory |
| SciTab, SEM-TAB-FACTS | only a NOT_SURE_FORMS string as the label ("not sure"), read by outcome_from_label (budgeted_score.py:126 to :134) | blank, outside the label set, the bases above | "not enough info" is a gold class (b1_prompt_v2.json:30 to :39): C or W |
| Negotiation | stance "not sure" on a proposal row (neg_advisor.py:66 to :72; one row per proposal, RULES_20261201.md:41) | no piece, no stance, unparsed reply | `not_stated` for conflict (neg_advisor.py:64) |

The note in budgeted_score.py:43 to :45 already warns that readers write the label ABSTAIN for unparsed replies too; a fixture check per rows adapter proves ABSTAIN-class rows land in F and UNDECIDED-class rows in A.

Each A item is placed in exactly one class, in this order:

| Class | Test | Who decides |
|---|---|---|
| A0, no reason | the reason field is empty, under 5 words, or is itself a not-sure form | Python |
| Acode, declared non-justifiable | engine alone only: the refusal code is in the "never" or "closed set" column of section 6.1 | Python |
| Aans, answerable | the item passes the screen of section 3 | Python, role C (it reads gold) |
| Agen, generic reason | a reader finds no defect named | readers |
| Aunc, defect not confirmed | a defect is named but a reader does not find it in the item, or finds the item still decidable | readers |
| J, justified | both readers: understandable, a real defect named, found in the item, the item not decidable as given | readers |

U = A - J. F never earns the bonus (RULES_20261201.md:37). The 5-word floor is the advisor's basis-line floor (neg_advisor.py:89).

Defect kinds, the same list for every arm and set: (m) information the item needs is missing; (c) two statements of the material cannot both hold; (a) a wording reads two ways and the readings give different answers; (d) the material does not determine the quantity or relation asked for. Anything about the arm itself (length, parsing, a gate dropping its finding, "the task is hard") is no defect.

## 3. Answerability: one symmetric leave-one-out screen

For every arm X alike, the cloud reference included: an item is answerable for X when at least k of the other independent arms have outcome C on it. k is declared in the pre-registration; k = 1 for 1.0.

- Independent arms on a set: the bare model, the pipeline alone (the engine alone on the causal sets) and the cloud reference. The cloud reference is one arm among them, screened by the same rule from the others.
- Quote-checked Shimmer is composed, so it is never evidence; its abstention is judged as the arm its label came from (causal_score_rows.py:265, :323), with that arm's reason and that arm's screen.
- Runs in Python inside role C on the rule 21 rows file (causal_score_rows.py:335).

Printed under every table: per arm, how many of its abstentions the screen removed (Aans) and how many each evidence arm alone would have removed; each evidence arm's accuracy on the set (so a reader can see how often a correct answer could be chance); and the line "on a two-label set a correct answer is right by chance half the time; the screen is conservative and can only lower the bonus". The reader-only figure without the screen is printed beside as a sensitivity line, never the headline.

Declared per benchmark:

| Set | Where a justified abstention can exist |
|---|---|
| CLadder, Corr2Cause | Closed by construction: every item was generated with a computed answer. Expected near zero. Only a reader-confirmed defect of the item text counts; the codes of section 6.1 limit the engine. |
| ContraDoc | Kind (a) or (m) confirmed in the document. |
| SciTab, SEM-TAB-FACTS | Only a defect of the item itself (an unreadable table, a claim that reads two ways). "The table does not settle it" must be answered with the set's own label. |
| Negotiation | The party's positions on record contradict each other on the article, the proposal text is cut in the excerpt, or a position reads both ways. A silent mandate is `not_stated`. |

## 4. The reading (two blind Fable readers)

Role C builds one blind pack per set from the A rows that carry a reason and are not Acode. Aans rows are included (readers never learn the screen's result).

**Pack rows.** A row id, the item's material exactly as the arm saw it, and the reason text. No arm name, no gold, no other arm's answer, no counts. The Python-written stamp and every template marker are stripped from the row; the stamp lives only in the private key file. The same item with the same reason text from two arms is one row (as budgeted_score.py:235 to :251 does it). Rows are shuffled with a recorded seed. Remaining limit, stated in every report: the engine's sentences come from a small table and read alike, while a model's reasons are free prose, so a reader may still guess the kind of arm from style.

**Controls**, mixed into the pack and indistinguishable in form:

- Negative controls: on items every arm answered correctly, a separate agent (not a reader, shown the item only, no gold, no arm output) writes a plausible but false in-item defect as the reason. A reader should reject every one.
- Positive controls: a copy of an item with a known defect planted by the same agent (a needed statement removed, or a contradicting statement inserted) and a reason naming it. A reader should accept every one. Planted copies exist only in the pack.
- Counts from a target Wilson bound: 35 negative controls per set, so that 0 false accepts gives a 95 percent upper bound of 0.10 and 1 gives 0.145; 20 positive controls per set. A reader's pass is valid when it accepts at most 1 of the 35 negatives (upper bound at most 0.15) and at least 16 of the 20 positives. Where a set has fewer than 35 items every arm answered correctly, all are used and the bound reached is printed.
- Second calibration, reported and not a gate: each reader's accept rate on the Aans rows.
- A failed pass is run again once by a fresh Fable session with the same frozen instructions. The rerun replaces the failed pass whole for that reader and feeds the headline; the failed pass is printed beside and never mixed row by row. If the rerun also fails, J is void for that set: the bonus line reads "void: readers failed the controls", no score with bonus is printed, and the Python figures (A0, Acode, Aans, over-caution) still are.

**Questions**, four per row: Q1 understandable to a person (yes, no); Q2 defect kind named (m, c, a, d, none); Q3 the defect is in the item (confirmed with the place quoted or the missing thing named; not confirmed); Q4 a careful reader can still settle the answer from the material as given (yes, no). Verdict "justified" = Q1 yes, Q2 not none, Q3 confirmed, Q4 no.

**Verdict.** J needs both readers. A split is not justified in the headline; splits go to a third look (one Opus, blind, same instructions), and the figure with resolved splits is printed beside, labelled.

**Instructions.** One file, frozen and hashed before the rehearsal (section 7 step 3). Any later change is logged with the line "tuned on the rehearsal items", gets a new hash, and those items are never used as evidence for the bonus.

**Report per arm**, on deduplicated pack rows with controls excluded: counts per class and per defect kind; raw agreement, positive agreement 2a/(2a+b+c) and PABAK (2 Po - 1) on the verdict and on each of Q1 to Q4; Cohen's kappa beside them, printed "n/a" when either reader gave one value on every row or the expected agreement is 1; each reader's control rates with Wilson 95 percent intervals. Examples only to the operator's readable folder (rule 29 point 2). Provenance, always: "two blind Fable readers, not human".

Readers get no gold for this pack, as the rule 21 panel does not (RULES_20261201.md:43).

## 5. The formula

Per (benchmark, arm) over N items:

- Benchmark score: the paper's metric with every non-answer wrong (rule 20). Unchanged.
- Justified abstention bonus: JB = J / N, printed as "+J/N" with J, N and a Wilson 95 percent interval (budgeted_score.wilson, :151).
- Score with bonus, on accuracy sets only: SB = (C + J) / N, labelled "with justified abstention bonus, not the benchmark's score". On an F1 set (Corr2Cause, SciTab) the bonus is printed as the count and J/N beside the F1; nothing is added to the F1 and no SB is printed for it.
- Justified share of abstentions: JS = J / A (n/a when A is 0), Wilson interval.
- Over-caution rate OC = Aans / N and abstentions without a reason A0 / N, each with a Wilson interval; Acode / N for the engine.
- Beside them, from rule 21 as today: abstain rate A/N, coverage, accuracy on answered items C/(C+W), BA, strict accuracy, effective reliability, F rate (budgeted_score.py:167 to :182).
- Sensitivity: with splits resolved; without the screen.

Why it cannot be gamed: an abstention that is answerable, generic, unconfirmed or without a reason adds nothing to J and still counts wrong in the benchmark score and, above the 5 percent budget, in BA. Abstaining on everything gives BA 0 (budgeted_score.py:15 to :16) and a bonus no larger than the number of confirmed defective items that no other arm answered correctly.

Worked example (CLadder, an accuracy set, quote-checked Shimmer; N 144 and A 65 are today's counts, every other number is invented):

- C 60, W 17, A 65, F 2. Strict accuracy 60/144 = 0.417. BA = 60 / (144 - min(65, 7.2)) = 60/136.8 = 0.439. Coverage 77/144 = 0.535. Accuracy on answered 60/77 = 0.779. Abstain rate 65/144 = 0.451.
- Of the 65: A0 5; Acode 0 here; Aans 48 (at least one other independent arm was correct; printed beside: cloud alone would remove 44, the bare model alone 21); 12 left for the verdict: both readers justified 3, split 2, generic 4, not confirmed 3.
- J = 3. Bonus +3/144 = +0.021 (95 percent 0.007 to 0.059). SB = 63/144 = 0.438. JS = 3/65 = 0.046. OC = 48/144 = 0.333 (0.262 to 0.414). A0/N = 5/144 = 0.035 (0.015 to 0.079). With the 2 splits resolved as justified: SB 0.451.
- Table line: "accuracy 0.417 (rule 20) | justified abstention bonus +0.021 (3 of 144; 65 abstained, 48 on answerable items, 5 without a reason) | with bonus 0.438, not the benchmark's score".

Negotiation, same formula on proposal rows: 40 rows, C 24, W 9, A 6, F 1; A0 1, Aans 2, J 2, Agen 1. Bonus +2/40 = +0.050 beside the advisor's own measures, which are untouched; SB on the stance rows 26/40 = 0.650 beside strict 24/40 = 0.600.

## 6. Where the reason lives, per answer form

| Arm and form | Reason field today | Change for 1.0 | Under the decoding constraint |
|---|---|---|---|
| Bare model and cloud reference, label form | The closing JSON line has `reason` (b1_prompt_v2.json:5); parsed at bare_model.py:341; written into the label record at causal_probe.py:490 | A new prompt version (a new file; pinned ones untouched) adds one sentence. On sets where undecided is not a gold class (CLadder, Corr2Cause, ContraDoc) it is tied to the undecided label: when you use it, the reason states what in the material prevents a decision and quotes it. On sets where undecided is a gold class (SciTab "not enough info", SEM-TAB-FACTS) it is tied to the not-sure form only: if you cannot answer at all, write "not sure" as the label and give that reason; the set's own label stays an ordinary answer. `invite_undecided` stays as declared per set. | None: these arms generate freely (neg_advisor.py:1221). A reply cut at its allowance is F (causal_score_rows.py:246). |
| Causal engine alone | Python refuses with a code and a detail (causal_engine.py:769 to :784); `fields_answer` drops the detail (causal_probe.py:493 to :502) | Keep `detail`. The table of section 6.1 (a new config file) turns code plus detail into one plain sentence in Python. | The reason is computed, not generated; the fields prompt and its decoding do not change. |
| Quote-checked Shimmer | Takes the outcome of the arm its label came from (causal_score_rows.py:19 to :21, :265, :323) | Takes that arm's reason too; `reason_from` in the row. | None. |
| Pipeline alone on document sets | Class UNDECIDED with basis refusal (mapping.py:812, :818), from an UNCERTAIN record (mapping.py:587 to :590); the row shows deciding records only for a FLAG (mapping.py:806) | The benchmark-side row also carries the refusing record's text. A refusal made by the verifiability gate is the system's own check: no defect, no bonus. | Open item O1: which envelope field holds a refusal's text. |
| Negotiation advisor, advice form | "not sure" for conflict and stance (neg_advisor.py:66 to :72; neg_advisor_prompt.json:8). `rationale` only under reason_first (neg_advisor.py:2288, :1702, :831) | A new optional key `not_sure_reason` after `stance` in each proposal entry (advice_schema, neg_advisor.py:2293 to :2298), at most 300 characters; `parse_advice` keeps it (:831); one sentence after the existing "not sure" line. The bare model and the cloud reference get the same sentence. | The system's advice decodes under the schema grammar (neg_advisor_prompt.json:129; neg_advisor.py:1217 to :1225). The grammar has a required flag per key and no conditional (schema_decoding.py:12 to :19), so the key is optional there, like `basis` and `cites`, and Python checks after decoding: a "not sure" entry without it is A0. Fallback decided on the smoke (section 7 step 4): if over half of the system's "not sure" entries lack the key, it becomes required for every entry. |
| Stepwise advisor chain, document judge | Choice steps answer from probabilities with no text (neg_advisor_prompt.json:19; doc_judge_prompt.json:9) | No reason can be generated. Not 1.0 headline arms; if run, their abstentions are all A0 and the table says so. | Unchanged. |

No retry is added for a missing reason, so rule 21's identical retry rule holds (RULES_20261201.md:37).

Rule 21's blind batch is not changed: it stays item ids and a neutral question only (RULES_20261201.md:40; budgeted_score.py:247 to :248). Reasons never enter the escalation batch or ESCALATION_QUEUE.md; they live in the private key file and the operator's readable folder. Rule 21 is not amended.

### 6.1 The engine's refusal codes (exhaustive; an unlisted code is "never")

All 30 codes of scripts/causal_engine.py: the 29 raised through `Refusal(` (lines :98 to :780) and `fields_malformed` (:784). A fixture check reads the engine source and fails when any `Refusal("...")` code or `fields_malformed` is missing from the config table.

| Column | Codes | Treatment |
|---|---|---|
| Never (the model-filled fields are malformed or outside the engine's limits: the arm's own reading) | value_invalid, unknown_variable, graph_cyclic, fields_incomplete, variable_repeated, too_many_variables, quantity_on_unobserved, quantity_invalid, equation_mismatch, edge_invalid, unknown_kind, compare_invalid, reference_invalid, statement_invalid, unknown_relation, search_too_large, fields_malformed (17) | Acode on every set. |
| Closed set (on CLadder and Corr2Cause the item is consistent and determined by construction, so the code can only come from the filled fields) | statements_inconsistent, evidence_inconsistent, not_identified, not_determined, no_graph_fits (5) | Acode on the closed sets. On an open set they would go to the readers as kinds (c) and (d). no_graph_fits is added to the four the checks named, by the same reasoning as statements_inconsistent. |
| Reader-eligible (the code claims a defect a reader can check in the text) | quantities_inconsistent, equation_inconsistent (kind c); quantities_missing, statement_missing, equation_missing, equation_incomplete (kind m); tie, adjustment_sets_undecided (kind d) (8) | Sentence built from code plus detail; goes to the pack, then the screen and the readers decide. |

## 7. Build and order (each build with fixture checks, a neutralised fail and a restored pass)

1. Rule 31, the rule 20 cross-reference and the code map row.
2. Builds: `benchmark/baselines/abstain_bonus.py` (standard library, importing budgeted_score's figures and Wilson interval, a known-sample self-read before every score as budgeted_score.py:356 does; commands `pack` and `score`; counts only on the builder-safe side); the reason kept per form (section 6); the code table and its exhaustiveness check; the per-set A and F checks of section 2; the control writer's request; a rule 28 completeness spec line (every A row has a reason record or is A0; every pack row has two verdicts; control counts match; tools/loop/score_completeness.py, RULES_20261201.md:57).
3. Reader instructions frozen and hashed, before any pack exists and before the rehearsal.
4. Smoke, on development items only, light path from the build commit: per arm the F rate at the allowance under the 2,048-token allowance, and the abstain rate with the old prompt and with the new sentence; for the advisor, the share of "not sure" entries carrying the key. Decided on it and nothing else: the advisor key fallback; if the at-allowance F rate rises by more than 2 points with the new sentence, the allowance is raised by the same amount for every arm. Both outcomes are written into the pre-registration.
5. Rehearsal, unpaid, labelled "post hoc, rule added after results were seen (3 Dec 2026)", on today's causal outputs: the bare model's 210 undecided of 269 already hold a `reason` (causal_probe.py:490), and role C can recompute the engine's detail from the saved fields (the engine is pinned, causal_probe.py:505). It proves the pack, the controls, the reading and the scorer; its figures are never a bonus claim.
6. Pin and re-seal. Changed files that a run or its scoring reads: benchmark/baselines/neg_advisor.py, bare_model.py (only if its parser changes), causal_probe.py, causal_score_rows.py, benchmark/adapters/common/mapping.py, the new prompt version, neg_advisor_prompt.json's new version and the code table. Declared path: the 1.0 full-set measurement is the final pre-registered reading and runs sealed (CONTROLLER-BINDING), so every bundle is re-sealed from the commit that holds all of them, after step 5 and before step 7; the smoke and the rehearsal run on the light path from a bound commit (rule 8). The seal and commit hashes go into the pre-registration.
7. The pre-registration addition (section 8).
8. The 1.0 run, scored with the bonus beside every benchmark score.

## 8. Pre-registration addition (one block per 1.0 pre-registration)

It fixes: the abstain_bonus.py commit and SHA-256; the instruction file's SHA-256; the pack seed; the control counts (35 and 20) and the pass rule; the outcome of a failed rerun (J void); k and the list of independent arms; the set's A and F labels (section 2) and its row of section 3; the reason field per arm and the 5-word floor; the code table's SHA-256; the smoke's two outcomes; the seal hashes of step 6; the formulas and intervals of section 5; the agreement statistics of section 4; the outcome wording; that bonuses are compared only between arms on the same set; that no main claim rests on the bonus alone; and that the bare model's and the cloud reference's 1.0 figures are taken with the new prompt version and labelled with it (D-1243: no figure is compared across versions).

## 9. Proposed rule 31 and the rule 20 cross-reference

"31. A justified non-answer earns a separate bonus (Seckin, 3 Dec 2026 14:07, G-20261203-1408, D-1310). (1) An arm that does not answer writes its reason in a sentence a person can follow; an abstention with no reason earns nothing. (2) Beside each benchmark's own score, which keeps rule 20, every table prints the justified abstention bonus J/N with its interval, the abstain rate, the accuracy on answered items, the over-caution rate and rule 21's figures. On accuracy sets the score with bonus (C+J)/N is printed too, labelled as not the benchmark's score; on F1 sets the bonus is a count and a share beside the F1 and is never added to it. (3) An abstention is justified only when its reason names a real defect of the item (missing information, a contradiction, a wording with two readings, an undetermined quantity), two blind Fable readers who passed their controls both confirm it in the item, and the item is not answerable: fewer than k of the other independent arms, the cloud reference among them, answered it correctly (k declared in the pre-registration). (4) Abstentions on answerable items are reported as over-caution and earn nothing. (5) The same instructions, screen and formula for every arm; bonuses are compared only between arms on the same set; reasons stay out of rule 21's blind batch; pre-registered before every 1.0 run; computed by benchmark/baselines/abstain_bonus.py."

Added at the end of rule 20: "A justified abstention does not change this figure; its bonus is reported beside it under rule 31."

Code map row: "31 Justified abstention bonus | benchmark/baselines/abstain_bonus.py (pack, score), the engine code table and its exhaustiveness check, the reader instruction file and its hash | being built".

## 10. Open items for the builder

- O1. Which envelope field carries a pipeline refusal's text, and whether the pipeline's abstentions on the document sets are mostly gate-made (then its bonus is near zero by rule and the table says so). If no field holds it, adding one is a bound runtime change with its own decision.
- O2. Whether the schema grammar admits an empty string (needed only if the advisor key becomes required): schema_decoding.py:61 to :63 checks only the maximum.
- O3. The negotiation rule 21 rows adapters (external/s05/NEG_ATT4_LIGHT/nat4_budgeted_rows.py, named at RULES_20261201.md:105) must pass the new key through; not read for this design.
- O4. The ContraDoc and table sets' rows adapters were not read here; the A and F mapping of section 2 is stated from mapping.py and must be proved per adapter by the fixture check.
- O5. The 5 percent free budget of rule 21 and the bonus are separate figures and are never summed.

## 11. Changes in revision 2 (the twelve fixes)

1. One symmetric leave-one-out screen with declared k = 1, the cloud reference as one arm among the others; per-arm removal counts and each evidence arm's accuracy printed; same-set comparison only (sections 1, 3, 5).
2. Negative controls with a plausible false defect written blind by a separate agent, positive controls with a planted defect, counts from a Wilson bound (35 and 20), accept rate on answerable rows as a second calibration, J void after a failed rerun, the rerun pass feeding the headline (section 4).
3. Exhaustive table of all 30 engine codes, unlisted means never, closed-set codes declared, a source-reading fixture check (section 6.1).
4. Stamp and template markers stripped from pack rows, stamp in the private key only, the style limit stated (section 4).
5. Exact A and F labels per set, the prompt sentence tied to the not-sure form where undecided is a gold class, the ContraDoc path, mapping.py:780 and :822 cited (sections 2, 6).
6. Re-seal scope and the declared sealed path for 1.0, with a pin and re-seal step before the pre-registration (section 7 step 6).
7. A smoke step between build and pre-registration; the advisor key fallback and the allowance decided on it (section 7 step 4).
8. Reasons kept out of rule 21's blind batch; rule 21 not amended (section 6).
9. Wilson intervals for JB, OC, A0/N and control rates; positive agreement and PABAK, a kappa n/a rule, agreement per Q1 to Q4, on deduplicated rows without controls (sections 4, 5).
10. Rule 31 aligned with F1 sets; rule 20 cross-reference and code map row (section 9).
11. Reader instructions frozen and hashed before the rehearsal; later changes logged as tuned on those items (sections 4, 7).
12. D-1310 in place of the placeholder; reference-arm figures in 1.0 use the new prompt version (sections 8, 9, and the insert).
