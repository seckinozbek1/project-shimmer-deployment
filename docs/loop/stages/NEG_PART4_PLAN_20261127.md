# D-992 part 4: the new negotiation benchmark, merged plan of two blind Fable planners (27 November 2026, planning only)

Two Fable planners answered the same brief independently (scratchpad PART4_BRIEF_20261127.md). This file merges them; where they differ both are given. Nothing here is run, priced into a launch or adopted until two blind Opus agents approve it. Targets are proposals; the operator may change them, and they are fixed in a dated pre-registration before any run.

## Two findings both planners made independently
1. Next-round fates on synthetic cards are drawn at random. tools/neg_synth.py draw_hidden draws stances (about line 525) and fates (about lines 528 to 544) from separate draws; nothing ties a fate to a stance, a red line or anything the model reads. So on any synthetic set M10 (bargaining points) and M4 (advice matches the next round) cannot beat the prior, for any model: their figures there are at chance by construction. The lead checked the code and confirms it.
2. Red-line v2 (branches wed/redline-src and wed/redline-wire) is not ready to merge: classify_red_line receives rounds = len(rounds_opposed), which counts the current round, so one earlier round passes where AM-5 needs two earlier rounds' texts; `entered` is hard-coded False (#278's operator red lines should feed it); one value has three names (inferred_history, earlier_rounds, "given by the operator"). Earlier rounds' texts are also not in today's items (NEG_ROUND2_D798 row 2).

## 1. Public measures to borrow (no public benchmark covers red lines on treaty text)
- Abstention: AbstentionBench (https://arxiv.org/abs/2506.09038), abstention recall, precision, F1.
- Selective prediction: coverage and selective risk (https://arxiv.org/abs/2006.09462; survey https://arxiv.org/abs/2407.18418); effective reliability (+1 right, minus c wrong, 0 abstain; https://arxiv.org/abs/2204.13631, link not opened by the planner).
- Separate answerable and unanswerable scores: SQuAD 2.0 (https://arxiv.org/abs/1806.03822); ContractNLI's NotMentioned class (https://stanfordnlp.github.io/contract-nli).
- Task framing only: NegotiationToM (https://arxiv.org/abs/2404.13627), LLM-Deliberation (https://arxiv.org/abs/2309.17234), "Are LLMs Effective Negotiators?" (https://arxiv.org/abs/2402.13550).

## 2. Targets (proposed)
- Every scored row gets a key status computed in Python from card facts: decidable or cannot tell.
- Red lines, a new measure: per persona position one of entered, earlier rounds, claimed but unconfirmed, cannot tell. Proposed: "cannot tell" recall at least 0.80 and precision at least 0.70 (the form of NEG_BAR line 4); planner A adds red-line F1 at least 0.60 on decidable rows, planner B macro-F1 over the four at least 0.70 and a false red-line rate at most 0.10.
- M10 and M4 as selective forecasts on decidable rows: the interval's lower end above the best Python baseline (prior constant; "what was held stays held"; planner A: by 0.10), above always-abstain and never-abstain; coverage of decidable rows at least 0.50 (A); effective reliability above 0 at c = 1; abstention recall at least 0.80 on cannot-tell rows; D-712's per-fate floors kept; at most 10 points below the cloud (D-842) (B).
- Written before any run, in one dated hash-bound pre-registration: the status rule, the baselines, c, the coverage minimum, the class floors, min_earlier_rounds and one source name, set sizes and the batch minimum per status, the three model ids and the family-overlap limit, one look per set; a NEG_BAR amendment citing 0.60 as "original bar D-709, not reached" with D-995's reason.

## 3. Scorer path
- tools/score_neg_advisor.py: red_line_source and na.read_red_lines read the record's rule name (no name reads as v1); a v2 status part beside red_line_part with its own counter; selective figure functions; NEG_BAR_LINES_V2 beside the untouched NEG_BAR_LINES, chosen by the set's declared benchmark version; red_line_outcome's batch minimum becomes one per status.
- Advisor: a "cannot tell" stance in the advice form (a system change, developed on synthetic items); planner B: Python decides `entered` and one-round cannot-tell, the model reads only items with history.
- Branches: rebase wed/redline-src then wed/redline-wire, fix the two defects, map #278's operator red lines to entered; two reviews, a rented check, merge.
- Not a scorer change after results: a versioned path pre-registered before any reply of the new sets, with a fixture proving v1 records still give 0.955, 0.393 and 0.299. Is one: any change to how saved answers are read, to class mapping or thresholds, or to any v2 definition once a v2 reply exists.

## 4. Items
- The sampler needs fates that depend on declared, visible facts with declared probabilities (for example, a wording crossing an entered or earlier-rounds red line is never kept); otherwise every M10 and M4 row is cannot tell. Items need earlier rounds' texts. A new sampler version and new small-call prompts.
- Conditions (B): one round with nothing entered; entered red lines; three or more rounds repeated and never conceded; three or more rounds conceded once (decoy); crossed with the four party structures and both record kinds; at least 5 items per cell (MIN_CELL).
- Sizes: development 24 (B) or 36 (A); validation 40; pilot only if money allows.
- Annotation: Opus and Haiku, two blind rounds, Cohen's kappa at least 0.60 per field (status, determinable), between annotators and against the card key; below it the set's targets are "not assessable", never lowered.

## 5. Stages and money (money above the floor about 13.6 to 17 USD; one step under 5 USD)
| Stage | What | USD |
|---|---|---|
| 0 | Pre-registration, sampler and scorer design, branch fixes, fixtures, card-only status counts and baselines (no model), the table of section 6 | 0 |
| 1 | One rented check of the branches together (red line, scorer v2, API activation) | 1.0 to 2.2 |
| 2 | Generate development (24 to 36 items, Claude API) | 1 to 3 |
| 3 | Annotate development, two rounds | 1 to 3 |
| 4 | Generate and annotate validation 40, two steps | 3.0 to 4.5 |
| 5 | System (and bare) on development | 1.5 to 3.6 |
| 6 | System on validation, one look | 1.5 to 2.0 |
| 7 | Cloud on 20 | 1 to 2 |
Total about 9.6 to 17.7 USD. Planner A: development-only fits (9.6 to 12.8), validation does not, so no target reading is possible on this money. Planner B: development plus validation fits at the forecast, not at the top of every range. Drop order if short: cloud, then system on development (or bare), then smaller sets; never annotation or the pre-registration. The pending 6-item API step draws on the same money.

## 6. Old scores beside the new reading (unpaid, from saved answers)
| Result | Original reading | Against the new benchmark |
|---|---|---|
| System, untouched 31: M10 0.393, M4 0.299 (cloud on 20: 0.381, 0.295; system on those 20: 0.407, 0.330) | target 0.60 (D-709), not reached; retired as ill-posed (D-995) | at the prior (chance level, p 0.753 and 0.938); no "cannot tell" was offered, so abstention is not assessable |
| Alpha red lines | "from the document" | firm wording found (claimed, unconfirmed); 0 red lines under v2 |
| Bare model | refused (reading alarm, D-1016) | refused, unchanged |
| M1 0.955 | 0.955 beside its target 0.60 (the target stays) | unchanged, target kept |
Nothing becomes a pass.

## Not checked by the planners
Live API prices (stages 2 and 3 are estimates); the private records and the spend store; the branches' tests (nothing run); whether a fate rule passes the cue screen; whether the untouched 31 are real or synthetic; NEGOTIATION_MEASUREMENT_PLAN.md body.
