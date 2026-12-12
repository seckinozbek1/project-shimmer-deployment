<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1403, DECK_CHANGE_LIST_20261209.md). Text for 11 slides; no deck
file is built. The 18-slide alpha deck is not in the repository, so it was not read; its figures still need checking
against this text when the file is found. Sources: SOURCES.md. This comment block is removed before use.
-->

# Shimmer: slide text (research preview 0.9.0)

## Slide 1. Shimmer

- Checking language-model advice at the moment of use
- Open-source document review and negotiation advice on open-weight models
- Research preview 0.9.0, December 2026

## Slide 2. The problem

- Training can make a model's values more durable.
- Cho et al. (2026): after supervised fine-tuning, the advantage of constitutional midtraining attenuates where the
  model must resist pressure or conflict in its context.
- Negotiation advice is such a setting: the pressure comes from the other party's text.

## Slide 3. The idea, and its status

- Put checks outside the model, at the moment of use, as a complement to training.
- This is a hypothesis. No measure of behaviour under pressure exists yet.

## Slide 4. How Shimmer works

- Python decides every check that arithmetic or a field can decide.
- Quote check: Python confirms that quotes appear word for word; where none passes, the bare model's answer is used.
  Applied after the review and the bare model have both run; a single review run is the review part only.
- Anything a model wrote unchecked stays visible and marked.
- A written constitution governs the agents; only the operator amends it.
- Built but off as shipped: per-proposal position blocks, red lines as a hard rule, one strategy line with linked
  reasons.

## Slide 5. How figures are kept honest

- Every figure names its version; versions are never mixed in one figure.
- The bare model and a cloud model stand beside each figure wherever they were run.
- Unanswered items count as wrong.
- Pass marks are written before scoring; anything chosen afterwards is labelled.

## Slide 6. Main result: 40 negotiation items not used before (3 December)

| Score | Bare model | Shimmer | Cloud model |
|---|---|---|---|
| Conflict (M1) | 0.480 | 0.643 | 0.923 |
| Advice matches next round (M4) | 0.404 | 0.462 | 0.532 |
| Open point (M10) | 0.332 | 0.322 | 0.518 |

- Quote-checked Shimmer before the advisor fix. M4 gain +0.058 (range 0.007 to 0.124). Most of the M1 gain comes
  from scoring (+0.017 when scored alike).
- Pre-registered reading: indicator only. On 13 to 16 percent of rows Shimmer's answer is the bare model's. The code
  check at that commit failed 4 checks beyond the known 11.
- Synthetic items written and labelled by Claude; the cloud model is Claude too.
- M4 and M10 measure prediction of the next round, not advice quality.

## Slide 7. Other items not used before

- ContraDoc, 14 documents (3 December, quote-checked new Shimmer): Shimmer 6, bare model 6, cloud 8 right; no
  difference shown; always giving the most common answer would score 13.
- 21 November, plain Shimmer: ContraDoc 7 of 8 (not distinguishable from chance; always "no contradiction" scores
  0.75); SciTab 11 of 15 (0.733, unanswered counted as wrong; 0.846 on the 13 answered, read twice after a reader
  fault was fixed, with the coverage rule loosened after the result was seen); negotiation conflict 0.955 on 31
  synthetic items, no baseline.
- Open point and stance: about level with the cloud model on 20 items; Shimmer's figures cannot be told from chance.

## Slide 8. Development: the gap to the cloud model

| dev36, 26 items | Conflict | Follows own position | Cites own position |
|---|---|---|---|
| C3 | 0.558 | 0.558 | 0.733 |
| C2 | 0.558 | 0.583 | 0.683 |
| Bare model | 0.350 | 0.500 | 0.283 |
| Cloud model | 0.783 | 0.792 | 0.833 |

- C1, C2 and C3 all missed their pass lines.
- Conflict is scored alike for every arm; cites own position = share of proposals where the party holds a position
  and the advice cites it.
- C2 and C3 are 10 to 23 points behind the cloud model. The target is no more than 10 points behind; only C3's
  cites own position meets it.
- Fixes chosen after earlier results on these items; development figures only.

## Slide 9. Blind readings

- Readers judge: (a) one coherent piece of advice, (b) logical, (c) strategic, (d) right source, (e) reasonable
  rationale.
- Single-answer readings drifted by up to 24 of 26 between readings of the same answers.
- Paired reading (10 December), score against the other five arms, 0.5 = even:
  (a) coherent piece of advice: cloud 0.82, C3 0.65, C1 0.62, C2 0.43, before the fixes 0.27, bare 0.22;
  (e) reasonable rationale: cloud 0.92, C3 0.48, C1 0.48, before the fixes 0.43, bare 0.35, C2 0.34.
- Development row, relative only; it cannot turn a missed pass line into a pass. The arms ran under different
  prompts. Readers are Claude Opus, like the cloud model, and may favour it.

## Slide 10. Causal questions and cost

- Development steps, fixes chosen after earlier results were seen. Causal calculator on 30 new Corr2Cause items:
  4 right, 0 wrong, 26 declined; bare model 0. No cloud run.
- A rationale wording fix was a step back on CLadder (3 right against 7, same 20 items).
- Cost on a rented A10 GPU: about 0.16 to 0.17 USD of machine time per negotiation item; 0.6 to 1.1 USD with the
  Claude role sessions linked to the run (list price).

## Slide 11. Next

- Beta: the final tests on the full sets, larger negotiation sets, a justified-abstention bonus, ablations.
- A standing check that every output makes sense to a person and every reason is tied to its output and the item.
- Hypotheses: catching indirect red-line breaches; causal links between negotiation rounds.
- Code and full results: GitHub, README and docs/RESULTS.md.
