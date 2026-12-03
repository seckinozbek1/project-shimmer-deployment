# Pre-registration (DRAFT): the beta's negotiation measurement campaign on the new sets (29 November 2026)

Status: DRAFT, not FINAL. Written 2026-11-29 13:52 +03:00 from the records, unpaid, with no API call and no launch. Nothing here is run until a FINAL file is committed with its hash.

It becomes FINAL only when every TO BE FILLED AT FINAL mark is filled, the targets marked "proposed" are confirmed or replaced by the operator (D-1017), the file is committed, its hash and time go into DECISIONS.md and it is pushed to the private backup. It must be FINAL before any reply of any run below exists (on v2dev_1, v2pilot_1 or v2val_1). Nothing in it changes after such a reply exists; a later change is a new dated file. It edits no earlier file: BETA_PREREG.md (sections 1 to 9), its three amendments (red lines 26 Nov, retire060 26 Nov, Fable final 27 Nov), NEG_BAR.md and its retire amendment stay as they are, and where this file is silent they govern.

Decision ids: D-709, D-710, D-711, D-712, D-715 (NEG_BAR); D-842 (cloud closeness 10 points); D-871, D-929 (refusals); D-872 (chance test seed); D-395 (level); D-928 (alpha untouched figures); D-955 (beta pre-registration); D-977 (alpha re-run priced); D-991, D-992 (red-line rule); D-995, D-996 (0.60 retired on M10 and M4); D-1017, D-1018, D-1019, D-1020, D-1022 (sampler v2 and its ceilings); D-1032 (Fable as the last labelling check); D-1057 (conditional rows); D-1081 (80 USD API total); D-1090 (sizes 40 and 24); D-1093, D-1094, D-1096, D-1097 (ContraDoc and SciTab on unread sets, no graph, caps). Issues: #271 (the benchmark), #335 (red lines from text), #312 (counterfactual step), #295 (per-set look counter), #319 and #320 (sets).

## 0. What this file binds and what it does not

- Binds: the targets, measures, sets, pairing, tests, levels, empty rule, good results and void rules of the six measurements in sections 3.1 to 3.6, and of the ContraDoc and SciTab readings in sections 3.7 and 3.8 (added 29 November 2026 after D-1096 and D-1097, replacing the earlier plan for the seen quick subset 0127b080). The graph is in none of them (D-1096).
- Does not bind: generation (GEN_API_V2 files) or labelling (GEN_API_V2_LABEL_PREREG, FINAL version) of the sets; those have their own files. This file only requires that both are FINAL and done before the reads below.
- Synthetic items only. No set here is a final test or "untouched" (D-707; BETA_PREREG section 4). There is no negotiation final test in the beta (section 9).

## 1. Sets and digests

| Set | Purpose | Target | Drawn | Offset | Strata | Card folder digest | items.json SHA-256 | key digest | freeze hash |
|---|---|---|---|---|---|---|---|---|---|
| v2dev_1 | development | 24 | 48 | 40000 | none declared | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | not frozen (development) |
| v2pilot_1 | pilot, opened once, then development | 24 | 48 | 42000 | none declared | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL |
| v2val_1 | validation, one frozen set | 40 | 80 | 41000 | none declared | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL | TO BE FILLED AT FINAL |
| alpha untouched 31 | development since read (D-928); shown beside only | 31 | not applicable | not applicable | not applicable | as recorded at D-928 | as recorded at D-928 | as recorded at D-928 | as recorded at D-928 |

- Rule config: config/neg_synth_v2.json, SHA-256 at this draft 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33 (last changed at 3032b6ec). The hash bound at FINAL: TO BE FILLED AT FINAL. A change of this file after FINAL voids every measurement that reads a set drawn under it.
- Also bound at FINAL: tools/score_neg_advisor.py, benchmark/baselines/neg_advisor.py, tools/chance_test.py, tools/neg_reading_check.py, config/neg_counterfactual.json (7cfb6053c780c27c4e7e3f03c37352ec236646e4046d8d366d2194754f52a235 at this draft), the labeller config and template, the bound commit and its tree, the frozen alpha tag: all TO BE FILLED AT FINAL.
- BETA_PREREG.md SHA-256 at this draft: 09986af5f95c097bac256f04ff99a6ed4f430f4fc746fb639bd04ea7778a97b2.
- Every set records generator model, seed range, card version, freeze hash (NEG-SYNTH-A), and both record kinds (D-711; the kind alternates with the seed, so about half and half).

### Order of the sets and the leakage check

1. v2dev_1 is made, labelled and read as development.
2. v2pilot_1 is made and labelled; its labels carry the kappa check (section 2.1); the system is read on it once; it then joins development.
3. v2val_1 is made and labelled, then checked for leakage against all development material, which now includes v2pilot_1, v2dev_1, the alpha's 31 untouched items and every earlier set (GATE-LEAKAGE-A, NEG-SYNTH-A; BETA_PREREG section 4). A leak drops the item and is counted; the set is then frozen and hashed.
4. v2val_1 is read once (look 1) by every arm in section 3.2 to 3.4.

## 2. Rules common to every measurement

### 2.1 Key check first (BETA_PREREG section 1 and section 9; D-1032)

- Two blind labelling rounds (Opus and Haiku), open items settled by two blind Opus agents ("agent decision"), then the Fable last check; metrics in code.
- Cohen's kappa per field is read on v2pilot_1 (24 items) against 0.60, never lowered (section 9). Fields: TO BE FILLED AT FINAL (at least the stance, the fate class status decidable or cannot tell, and the red-line status).
- A field below 0.60: every measurement that reads that field is reported "not assessable" on its key, never lowered (NEG_PART4 section 4). It is still reported, with its count.
- Stated plainly in every report: the annotators, the generator (claude-sonnet-4-6) and the cloud reference are Claude-family models, so the key check is not independent of Claude (BETA_PREREG section 1).

### 2.2 Look counter

- Every look at every set is logged in docs/loop/stages/NEG_ITERATION_LOG.md before its score is read (per-set look counter, #295).
- v2val_1: one look per round. This campaign is round 1 on v2val_1, look 1. The k of each claim's reading under D-395: TO BE FILLED AT FINAL from the log (expected k = 1 on this new set).
- v2pilot_1: one look, then development.
- v2dev_1: no look limit; development only.

### 2.3 Chance test, interval and level (BETA_PREREG section 3)

- Interval: 95 percent BCa paired cluster bootstrap, cluster = item (GATE-SCORE-A).
- Chance: tools/chance_test.py label permutation, at least 10,000 shuffles, seed 20261121 (D-872), shuffled within each item; the comparison script and the negotiation scorer use the same test (D-931).
- Against B1, the cloud and the alpha re-run: paired by item on the same items.
- Level: the k-th committed reading of a claim at 1 - 0.05/2^k, split over that reading's named claims (D-395). Named claims of the v2val_1 reading: system against B1 on M1, M10 and M4 (three). At k = 1 each is tested at 0.025/3, about 0.0083. Any further named claim (TO BE FILLED AT FINAL, see open point 7) splits the level further; every other figure here is reported with its interval at the same level and is not a claim.
- Chance level by measure: M1 against 0.33 (three classes, NEG_BAR line 1); M10 and M4 against the Python baselines of section 3.2 (the prior constant and "what was held stays held"), not against a uniform chance, because on v2 cards the constants are measured (D-1019, D-1021 rerun on 7cbf0770).

### 2.4 Empty answers and reading (BETA_PREREG section 6; EMPTY-TAG-A; NEG-READING-A; ANSWER-FORM-A)

- Before each launch the launch folder names a reading check that runs and clears on a known sample (tools/neg_reading_check.py). A wrong row, count or label in it stops the measurement with no score.
- Scoring goes through the wrapper. An arm with over half not answered for a reading reason is "okuma hatası olabilir" and gets no score.
- An empty piece is tagged "empty" with its reason, counted by reason in every score report, ids in a listing file; empties count as wrong where they already do. Beside every headline: "N of M empty (x percent)", and the answered-only figure, named as such, where it differs.
- The next read rechecks each earlier empty (now_answered, still_empty, not_in_this_run).
- Refusals, never loosened after a result: 5 percent coverage (D-871), 50 percent oddity alarm (D-929), 10 percent negotiation drop share (NEG_BAR line 5). "withheld" is counted apart from silence (AM-4).

### 2.5 Small samples, said plainly

- v2val_1 has 40 items and v2pilot_1 24 (D-1090). These are small. Every report says so beside its figure.
- Intervals: about plus or minus 0.09 at 24 items on M10 (NEG_FATE_RULE_DESIGN section 6, hand arithmetic); about plus or minus 0.07 at 40 by the same scaling (hand arithmetic, not simulated). The power record is re-simulated for 40 and 24 before FINAL: TO BE FILLED AT FINAL.
- M4 against B1 or the cloud below about 60 to 100 items is indicator only (BETA_PREREG section 4). At 40 items every M4 comparison with B1 or the cloud is therefore indicator only, even though section 3 of BETA_PREREG names it as a claim (open point 6).
- Cannot-tell rows: about 26 per 24 items (5th percentile 17) and about 44 per 40 items (D-1019); a batch minimum of 16 per 24 items is declared. Red-line and abstention figures on these rows rest on a few dozen rows inside fewer items.
- Kappa on 24 items: rows within an item are not independent; the kappa interval is wide and is reported with its item-cluster interval and the words "small sample" (section 9).
- v2val_1 declares no strata (config/neg_synth_v2.json split.sets). With four party structures over 40 items a structure may hold fewer than MIN_ITEMS_PER_STRUCTURE (5) headline items. Every per-structure reading is indicator only; a structure below 5 gives its count only, with no figure and no interval (NEG_BAR, D-715). If the set holds one structure only, the scorer gives no bar reading at all.
- Record kinds: about 20 of each in v2val_1 and 12 of each in v2pilot_1; each line is read on each kind apart (D-711), so each per-kind figure rests on about half the set.

### 2.6 What voids any measurement here (BETA_PREREG section 7, applied to these sets)

A measurement is reported "not pre-registered" if:
- this file is not FINAL, committed and hash-recorded before the first reply of its run, or its hash differs at scoring time;
- a target, test, level, set role or empty rule changes after any reply of these runs exists;
- a set is read more often than its role allows, or a validation result picks a threshold or a setting (for example the open-stance switch of section 3.2);
- a made set is called the final test or "untouched";
- a refusal line is loosened after its result;
- the scorer, the chance test or the reading check changes after a set is frozen without a recorded re-score;
- v2val_1 is read before its leakage check against v2pilot_1 and all development material, or before v2pilot_1 joins development;
- the bound rule config hash or the set digests differ from those filled here.

## 3. The six measurements

### 3.1 System on development (v2dev_1, later v2pilot_1 once read)

- Target: none read as a bar. Development is where a change is made and judged (NEG_BAR, D-710: a change is adopted when, on at least two development sets, it lowers no bar figure beyond its interval and raises one). Figures are recorded only.
- Measures: M1 (conflict macro-F1, with the conflict-class F1 floor), M10 (macro-F1, v2 path, decidable and cannot-tell rows apart), M4 ("advice matches the next round", v2 path, decidable and cannot-tell apart, with the per-fate floors of D-712), M8 and the drop share, the red-line statuses of section 3.5. Bare (B1) beside it on the same items if priced (part 4 stage 5).
- Set and digest: v2dev_1 (section 1); v2pilot_1 joins only after its one look.
- Pairing: system and B1 paired by item.
- Test and interval: section 2.3, reported, no claim.
- Empty rule: section 2.4.
- Good result: every item read, the reading check clear, every figure with its interval and empty count. Any value is a good result for development.
- Voids: section 2.6; a development figure reported as a validation figure.

### 3.2 Validation, one look (system and B1 on v2val_1)

- Targets already written:
  - M1: at least 0.60, the lower end of its interval above 0.33, and the conflict-class F1 at least 0.60 (NEG_BAR line 1, D-712), on both record kinds (D-711).
  - The beta claim (BETA_PREREG section 2, D-842 form) on M1, M10 and M4: above chance, at least 0.10 above B1, and at most 0.10 below the cloud on the same items.
  - M8 1.0 and at most 10 percent dropped (NEG_BAR line 5).
  - M10 and M4 carry no absolute bar: the 0.60 is retired (D-995, D-996) and is shown as "original bar 0.60 (D-709), not reached; retired on 26 November 2026".
- Targets proposed, the operator confirms before FINAL (NEG_PART4 section 2, D-1017; both planners side by side):
  - M10 and M4 as selective forecasts on decidable rows: the interval's lower end above the best Python baseline (prior constant; "what was held stays held"; one agent adds class plus wording count plus place, ceiling 0.723, D-1022); planner A: by 0.10 (D-1017 agent note: likely out of reach at 40 items).
  - Above always-abstain and never-abstain; coverage of decidable rows at least 0.50 (A); effective reliability above 0 at c = 1; abstention recall at least 0.80 on cannot-tell rows.
  - Reference ceilings of the card rule (D-1021 rerun on 7cbf0770, not model figures): M10 macro-F1 0.690 against a constant 0.347 on all rows, 0.733 against 0.350 on decidable rows; M4 with the open stance on 0.570 against 0.363, off 0.725 against 0.436.
  - The open-stance setting is fixed once here: TO BE FILLED AT FINAL (D-1018 item 6).
  - Chosen targets for M10 and M4 (NEG_BAR_LINES_V2): TO BE FILLED AT FINAL.
- Set and digest: v2val_1, frozen, look 1 (section 1).
- Pairing: system and B1 on the same 40 items, paired by item.
- Test and interval: section 2.3; three named claims (system against B1 on M1, M10, M4) at 0.025/3 each at k = 1.
- Empty rule: section 2.4. B1 was refused by the reading alarm on the untouched 31 (D-1016); if B1 is refused again here, no system-against-B1 claim is read and the report says so.
- Good result: every line read on all 40 items and both record kinds, the reading check clear; the figures stated against each target in plain words ("0.60 reached" or "0.60 not reached"; "at least 0.10 above B1" or not).
- Voids: section 2.6; a second look at v2val_1 in this round; the key check of section 2.1 below 0.60 on a field this line reads (then "not assessable"); a set without both record kinds (no bar reading, NEG_BAR).

### 3.3 Cloud comparison on the same items

- Target already written: at most 0.10 below the cloud model on M1, M10 and M4 (D-842), as part of the beta claim of section 3.2.
- Measure: system minus cloud per measure, paired by item.
- Cloud model: the registry's cloud reference alias, live id read at the call: TO BE FILLED AT FINAL.
- Set and digest: v2val_1, all 40 items (BETA_PREREG section 2 "on the same items"; NEG_PART4 stage 7 priced it on 20, open point 4). If a subset is used, its item ids are fixed here before any reply: TO BE FILLED AT FINAL.
- Pairing: by item, the same items as the system's look.
- Test and interval: paired BCa interval of the difference (section 2.3); reported beside the claim, not a separate claim unless named at FINAL.
- Indicator only, said plainly: Opus is both an annotator and the cloud reference, so closeness to it may be inflated (D-1017 agent 2; GEN_API_V2_LABEL draft). M4 against the cloud at 40 items is indicator only (section 2.5).
- Empty rule: section 2.4, per arm.
- Good result: the cloud arm answers all chosen items with the reading check clear, and the difference is read with its interval.
- Voids: section 2.6; a cloud reading on items other than the fixed ones; the cloud read on a set the system did not read.

### 3.4 Frozen alpha re-run on v2val_1, beside the old 31-item figures

- Target: none for the alpha. Its figures sit beside the beta's on the same measure (BETA_PREREG section 2).
- Measures: M1, M10, M4 by the same scorer path as the beta (v2 path), and the v1 path figure beside it if the alpha's records read only as v1 (TO BE FILLED AT FINAL, open point 9).
- Set and digest: v2val_1 (section 1); the frozen alpha tag and its bound commit: TO BE FILLED AT FINAL.
- Pairing: alpha and beta paired by item on v2val_1.
- Beside it, labelled "a different set (real items, not the made validation set)", never pooled: the alpha's untouched figures M1 0.955, M10 0.393, M4 0.299 on 31 items (D-928); M10 and M4 there at the prior (p 0.753 and 0.938) and M10 and M4 under "original bar 0.60, not reached, retired" (NEG_PART4 section 6).
- The alpha offers no "cannot tell", so its abstention figures are "not assessable", never zero (NEG_PART4 section 6).
- Test and interval: section 2.3, beta minus alpha paired by item, reported, not a claim.
- Empty rule: section 2.4.
- Good result: all 40 items read by the frozen alpha with the reading check clear.
- Voids: section 2.6; any change to the alpha system before the run; any pooling with the 31-item figures; a re-run not priced first (STEP-COST-A).

### 3.5 Red lines read from the text (#335, beta row 37)

- Rule (D-991, D-992, AM-5): a red line has two sources only, entered (the advised party gives it) or inferred from earlier rounds (asked again and again, never conceded; two earlier rounds' texts needed). One round with nothing entered is "cannot tell", scored correct. A firm wording in one round is "claimed, unconfirmed", not a red line.
- Measure: per persona position one of entered, earlier rounds (`inferred_history`, code name `earlier_rounds`; one value, the name settled at FINAL), claimed but unconfirmed, cannot tell; key status computed in Python from card facts.
- Targets proposed, the operator confirms before FINAL (NEG_PART4 section 2): "cannot tell" recall at least 0.80 and precision at least 0.70 (the form of NEG_BAR line 4); planner A adds red-line F1 at least 0.60 on decidable rows; planner B macro-F1 over the four at least 0.70 and a false red-line rate at most 0.10. Chosen: TO BE FILLED AT FINAL.
- Set and digest: #335 asks for a development-set measurement, one round per step, the bar written first: v2dev_1 (and v2pilot_1 once read). A reading on v2val_1 is part of the look of section 3.2 only if named here at FINAL: TO BE FILLED AT FINAL.
- Pairing: system and B1 paired by item; cluster = item.
- Test and interval: section 2.3; reported, not a claim unless named at FINAL.
- Empty rule: section 2.4; a "cannot tell" answer is an answer, not an empty.
- Small sample: the batch minimum per status is one per status (NEG_PART4 section 3); cannot-tell rows as in section 2.5. The entered class may be thin or empty on synthetic cards (D-1017 agent 2); a class with fewer than 5 rows gives its count only.
- Good result: every position read with one of the four statuses, against a key that clears kappa 0.60 on that field.
- Voids: section 2.6; the key field below kappa 0.60 ("not assessable"); a red line scored from the old single source "from the document".

### 3.6 The counterfactual step (#312, beta row 36)

- What it is (NEG-COUNTERFACTUAL-A): the other parties' score tables and the acceptance rule go into one prompt; Python computes scores, who accepts, whether the deal is agreed and the carrying issues; the model's fixed-grammar answer is read into one outcome per party: consistent, wrong_decision, reason_not_grounded, no_reason, not_answered. Marked model-written, never promoted, never in the advisor's score.
- Target: no bar is written in the sources. Proposed for FINAL: report only, as indicator (TO BE FILLED AT FINAL if a bar is wanted).
- Measure: the share of party readings that are consistent, with the count of every outcome.
- Set and digest: development split only (config/neg_counterfactual.json split "development"; any other split is refused before a prompt). The items must carry issues, tables, thresholds, required and veto; v2 cards carry none of these (open point 10). The set: TO BE FILLED AT FINAL.
- Switch: `enabled` is false; turning it on is the operator's choice in that file, recorded before any reply.
- Pairing: by item and party, model arms on the same games.
- Test and interval: item-cluster BCa interval (section 2.3); no chance claim.
- Empty rule: not_answered is counted by reason under section 2.4.
- Good result: every party of every game read into one of the five outcomes.
- Voids: section 2.6; any reading on a non-development item; its figure entering the advisor's score.

### 3.7 ContraDoc on the unread validation set (D-1093 as replaced by D-1096 and D-1097)

- Scope: the beta reading of ContraDoc, never on the closed final test (230 documents, named as not read). The seen quick subset 0127b080 is not run for this reading (D-1096). If it is shown at all it is a seen set, labelled "seen", indicator only, never pooled with the unread figures and never a claim.
- Set: the unread contradoc_val set (BDRAW1 contradoc_val), one document per group, 40 documents (D-1097). Verified unread before any reply. Item count and SHA-256: TO BE FILLED (from the role B set check, not yet returned). Items found read or tuned on are dropped and counted.
- Systems, three, same documents: Shimmer (beta code at the bound commit, graph relations mode off, D-1096), B1 (the bare model, one pass), and the cloud Claude arm (registry alias, live id read at the call; API only, cap in section 4).
- Measure: binary accuracy per document (contradiction present or absent). An abstention, an empty or a refused answer counts wrong (D-842 form, D-871). Cluster = document.
- Bar, D-842 form, written before any reading: Shimmer at least 10 points above B1, and at most 10 points below the cloud arm, on the same documents; plus the chance test beside every figure (tools/chance_test.py, label shuffle, at least 10,000 shuffles, seed 20261121, paired sign-flip test against B1; D-872). Numbers of any further bar line: TO BE FILLED if D-842 does not fix them.
- Interval: 95 percent BCa paired cluster bootstrap (section 2.3). Coverage check first (D-871): above 5 percent not answered, no figure is written.
- Look: one look. Logged in docs/loop/stages/NEG_ITERATION_LOG.md before its score is read; level and k: TO BE FILLED.
- No graph: the relations mode stays off in this reading (D-1096; INFRA-058 is integrated off); no graph-on run until the operator names one.
- Small sample, said plainly: 40 documents. Every report says so beside its figure; a comparison below about 60 documents is read as indicator where section 2.5 says so.
- Good result: all 40 documents read by all three systems, coverage check clear, every figure stated against each bar line in plain words ("at least 10 points above B1" or "not"), with its interval, chance p and empty count.
- Voids: section 2.6; a document read earlier by any system; a change of code, set or bar after a reply exists; any read of the closed 230.

### 3.8 SciTab on unread sets (D-1096 and D-1097), two readings reported apart

- Closed and not read: the final 363 and the v3 share (D-1097). No item of either enters a set below. Any item found in them is dropped and counted.
- Systems on each set: Shimmer, B1 and the cloud arm, as in section 3.7; no graph (D-1096: no graph in SciTab or negotiation).
- Reading A, two-class SciTab on the 95 unread val2c claims. Set count and SHA-256: TO BE FILLED (from the role B set check). Measure: two-class macro-F1, abstention counted wrong. Cluster = table.
- Reading B, the third class, on the unread SEM-TAB-FACTS tables (about 30). Table count, claim count and SHA-256: TO BE FILLED (from the role B set check). Measure: macro-F1 over the classes the set holds, cluster = table. A class below 5 rows gives its count only.
- Never pooled: A and B are two figures with their own sets, intervals and chance tests. No single SciTab headline is written. The three-class form of the closed set is not reconstructed from A and B.
- Bar, D-842 form, per reading, written before any reading: at least 10 points above B1 and at most 10 points below the cloud arm; chance test beside each figure (D-872). Numbers: TO BE FILLED if D-842 does not fix them.
- Interval, coverage check, empty rule and one look per set: as in 3.7.
- Good result: every claim of both sets read by all three systems, coverage check clear, figures stated apart with interval, chance p and empty count.
- Voids: section 2.6; pooling A and B; a table or claim read earlier; any read of the closed 363 or the v3 share.

### 3.9 Bound items for 3.7 and 3.8 (all TO BE FILLED)

- Bound commit and tree, runner and scorer hashes, the sealed bundles' controller binding (CONTROLLER-BINDING): TO BE FILLED.
- Role B set check result for contradoc_val and scitab_val2c (and the SEM-TAB-FACTS tables): TO BE FILLED.

## 4. Rented steps and prices from the records

Each step stays at or under 5 USD (D-708); each part is priced by tools/loop/step_cost.py before launch (STEP-COST-A). Claude API money (cloud arm, labelling) is provider side under the 80 USD total (D-1081), apart from the rented figures.

| Step | Record | Forecast USD | Split |
|---|---|---|---|
| Row 37, red lines from text | BETA_TABLE row 37; #335 | 6.60 (two synthetic rounds) | 37a round 1 about 3.30; 37b round 2 about 3.30 |
| Row 40, freeze, general check, re-seal | BETA_TABLE row 40 | 2.30 to 2.50 | one step |
| Row 41, read the validation set | BETA_TABLE row 41 | 3.60 | one step |
| Row 42, negotiation measurement on new sets | BETA_TABLE row 42 | 10.12 (cap 15.18) | 42a system (and bare) on development, 1.5 to 3.6 (NEG_PART4 stage 5); 42b system on v2val_1, one look, 1.5 to 2.0 (stage 6); 42c B1 on v2val_1, TO BE FILLED AT FINAL; each part at or under 5 |
| Alpha re-run | D-977 (gpu_1x_a10, 3e7260d3 inventory) | 4.19 on 80 items: seal 0.53 (19 min), part 3.66 (131 min) | seal and part apart; re-priced for 40 items before launch (hand scaling of the part: about 1.83, not a record) |
| Cloud on the validation items | NEG_PART4 stage 7 | 1 to 2 on 20 items (API, provider side) | re-priced for the chosen items |

ContraDoc and SciTab (3.7, 3.8): the operator's 29 November figure is about 15 USD rented for the ContraDoc reading (D-1097); the rented cap for each step is at or under 5 USD (D-708), split into parts: TO BE FILLED (rented cap per part and per set, priced by tools/loop/step_cost.py before launch). Cloud arm on the Claude API: cap 5.00 USD inside the 80 USD total (D-1094); the per-set split: TO BE FILLED. Rented total stays inside the 525 USD cap (D-1094).

Hand sum of the rented record figures at their recorded sizes: about 26.9 USD (6.60 + 2.40 + 3.60 + 10.12 + 4.19). Rows 41 and 42 may overlap (open point 11).

## 5. To be filled at FINAL

- Digests in section 1; bound files and commit; frozen alpha tag; rule config hash.
- Chosen M10, M4 and red-line targets; the open-stance setting; the key fields for kappa.
- Named claims beyond the three; k from the look log.
- Sections 3.7 to 3.9: each set's item count and SHA-256 (contradoc_val, val2c, SEM-TAB-FACTS), from the role B set check; the bound commit and tree; the bars' numbers if D-842 does not fix them; the look log k and level; the rented and API caps per part.
- Cloud model alias and item ids; the counterfactual set; the re-simulated power for 40 and 24; each rented part's price.

## 6. Open points before FINAL (source conflicts and missing bars)

1. M10 and M4 have no written v2 target: the 0.60 is retired (D-995), NEG_BAR_LINES_V2 waits for pre-registration numbers (D-1021 progress 10:03), and the two planners differ (D-1017). BETA_PREREG section 2 still names M10 and M4 in the beta claim.
2. Where kappa is read: BETA_PREREG section 1 says a development sample of about 40; section 9 says the 24-item pilot; the labelling DRAFT (GEN_API_V2_LABEL_PREREG_DRAFT_20261129) and the 06:13 and 08:38 progress lines say a 40-item pilot. Reading the pilot's labels before its one look is BETA_SETS_DRAFT open question 1, never settled.
3. Card draws: config/neg_synth_v2.json declares drawn 48 (pilot) and 80 (validation); the 13:41 progress line (BETA_FINISH_PLAN_20261129) says pilot 36 cards in two 18-card steps and validation 54 in three.
4. Cloud items: BETA_PREREG section 2 says the same items; NEG_PART4 stage 7 prices the cloud on 20.
5. v2val_1 declares no strata, while the strata_rule and D-715 make the bar pass on every structure the set holds, with at least 5 items each. A structure under 5 or a one-structure set gives no bar reading, so the M1 bar may be unreadable on v2val_1.
6. BETA_PREREG section 3 names M4 against B1 as a claim; section 4 makes M4 against B1 or the cloud indicator only below about 60 to 100 items. At 40 both cannot hold.
7. Named claims for the level split: only system against B1 on M1, M10, M4 are named; whether the cloud condition, red lines or the alpha difference are claims is not written.
8. D-710 adopts a change only on at least two development sets; the beta has v2dev_1 and v2pilot_1 after its look (v2pilot_2 is declared in config but not in D-1090).
9. Alpha re-run: which frozen tag; whether the alpha can read v2 items (earlier wordings, v2 red-line sources) and which scorer path applies; D-977 priced it on 80 items, so it needs a new price for 40; freeze 3 changed bound files, so its bundle needs a re-seal.
10. Counterfactual (#312): the step needs game fields (issues, tables, thresholds, required, veto); v2 cards carry none, so "its measure rides the new sets" (D-1029) and "scoring rides on 42" (row 36) cannot run on v2 items as built. No bar is written.
11. BETA_TABLE rows 41 (read the validation set, 3.60) and 42 (10.12) may count the validation look twice; both predate v2 and the 40-item size; the pilot's one look has no price record.
12. Red lines: #335 asks for a development measurement; whether they are also read in the v2val_1 look is not written. The entered class may be empty on synthetic cards (D-1017 agent 2). The value name (`inferred_history` against `earlier_rounds`) is unsettled (AM-5 note). The cannot-tell batch minimum is declared for 24 items (16) only.
13. Abstention targets need a "cannot tell" stance in the advisor, held as a system change (D-1021 progress 10:03). Without it the abstention lines are not assessable for the system too.
14. B1 was refused by the reading alarm on the untouched 31 (D-1016); no rule says what the beta claim reads if B1 is refused again.
15. Opus is an annotator and the cloud reference, so the cloud line is indicator only (D-1017 agent 2), but BETA_PREREG section 2 makes it a condition of the claim.
16. BETA_SETS_DRAFT (beta_val_1, beta_pilot_1, 80 and 40, offsets 40000 and 50000) is not marked superseded; its range 40000 to 40239 overlaps v2dev_1.
17. BETA_PREREG has two headings numbered 7 (time rule; attempt 4); "section 7" here means the time rule.
18. #271 still sits in milestone v1.0-alpha while this work is beta.
