# Pre-registration draft: legal-change flag on tools/diff_check.py (issue 309, D-833, D-1577)

Label on every figure: **pilot, planted cases only, not real-world coverage.** Draft, 13 December 2026. Nothing has been read on a model. Public pages keep the "future direction" wording unless the bar below is met.

D-1577: #309 is built as tools/diff_check.py (D-847, D-848, D-855: four declared kinds, one JUDGE question per kind decided from its probabilities, threshold 0.999). There is no second flag step. This pilot measures that check on planted cases.

## Question

Does diff_check, with its shipped threshold, settle Yes on the planted kind for a changed sentence that has a dropped condition, a one-way ban or a widened scope, and leave harmless rewording alone?

## Items and file hashes (fixed now, before any read)

30 invented pairs from `benchmark/dev_cases/build_legal_change_pairs.py`, seed 20261213, role words for parties, no held-out item. 21 planted (7 per type), 9 clean (harmless rewording). Each pair is one changed sentence between two unchanged ones.

| file | SHA-256 (of the text, line ends read as LF) |
|---|---|
| benchmark/dev_cases/legal_change_pilot/pairs.json | fef5400cf792e07553e87887533e1ca72bf07ba2ffdf1f3db4f4940ab364eec4 |
| benchmark/dev_cases/legal_change_pilot/planted_labels.json | ab9e8aba956e2abb09b0123575e5c0cb1f633a12e26e2ab5d7a392fd6e08c7ed |
| benchmark/dev_cases/legal_change_pilot/bar.json | b81d9aa67ad24734e9783ccfbc9c7d224b27bd7702b36a62a3e6861a0b6bb5b0 |
| benchmark/dev_cases/legal_change_pilot/templates.json | 3f1c33eaee32fd11791543639cdcd1c1dc71fe36878fcc76b46aad643aa5c9aa |

pairs.json is a diff_check accuracy set with no expected kind; the planted type is only in planted_labels.json, read only by tools/diff_check_pilot.py. A change to any file is a new pre-registration.

## Limit stated first: the pairs are easy

Every pair is a single, short, invented sentence with one clean edit of a declared type, between neutral filler sentences, with no competing clause, no defined terms and no long-range reference. Real contracts are none of that. A pass here says the check can see the three planted edits when nothing else is going on. It says nothing about real documents, other change types (an obligation that becomes a statement is declared but not planted), other languages or other models. n is 30 and 7 per type: wide uncertainty, no significance claim.

## Arm

One arm, one round: diff_check as shipped (tools/diff_check.json, threshold 0.999 from D-855, read from the file at the freeze), 4 questions per changed sentence, 120 in all, put by tools/diff_check.py replay_prompts and answered by the JUDGE agent's model. The model id is read from config/agent_registry.json (JUDGE: unsloth/phi-4-bnb-4bit, pinned files in config/tier0_jury.json) and recorded from each decision's own record row, never from reply text. How it loads: tools/runpod_jobs/rp_diff.py and pod_diff.py are pod_jury.py's run with the one juror whose model is the JUDGE agent's; the pod refuses to run any other model under the name. Limit: the pod asks one user turn in the model's chat template, with no system turn and a forward pass of the first answer token (diff_ask.py), not the pipeline wrapper's own rendering; the in-pipeline path is not measured by it. The pod renders each question as one user turn, in bf16 with sdpa attention (diff_ask.py), and this may differ from the rendering of the D-855 accuracy pass; the pilot's figures are the pod's, and a difference from D-855's in-sample 20 of 22 is not credited to the check alone. No retry: a question with no decision is a question with no decision.

## Measures (counted by Python, tools/diff_check_pilot.py)

1. Detection: planted pairs whose planted kind settles Yes, over 21; per type over 7. Beside it: pairs with a Yes on any kind, and Yes on another kind (wrong kind).
2. False-flag rate: clean pairs with a Yes on any kind, over 9 (strict). Full-coverage figure beside it: a clean pair with a question that has no decision also counts.
3. Every question is one of flag (settled Yes), clear (settled No), unsettled (`cannot tell`, a tie or under 0.999: an outcome, not a failure and not a flag) or no decision (the failed call). Counts of each are printed.
4. diff_check.score's own per-kind table over the same decisions, for comparison with D-855's in-sample figures (20 of 22 flagged, 2 false flags of 68 clean).

## Bar (written first)

Met only if all hold: detection at least 0.80 (17 of 21), at least 0.70 on each type (5 of 7), and the full-coverage false-flag rate at most 0.12 (1 of 9 at most). Conventional pilot figures, no evidence behind them; they sit below D-855's in-sample 20 of 22 so a pass is not a surprise on easy pairs. Rule 19 has no alpha figure to ratchet against. A miss is reported as a miss.

## Rule 20 line

Every pair gets a number. A planted pair with no settled Yes on its kind is a miss, including when its question has no decision. A clean pair with a no-decision question counts as a false flag in the full-coverage figure; the strict figure is printed beside it. No arm is "not read".

## Rule 21 line

diff_check has no abstain label to escalate; `cannot tell` is a settled-or-not outcome of the choice decision and counts as unsettled, never as an abstention bonus. Budgeted scoring (budgeted_score.py) is not used in this pilot.

## What the result can and cannot say

It can say whether the shipped check, threshold and model catch three planted edit types on simple invented text and how often it flags harmless rewording. It cannot support any claim about real contracts (see the limit above).

## Not sealed

A single, hash-pinned, pre-registered read, reported "not sealed" (BETA_PLAN_V2 section 7A, A-0). Freeze: commit and tree id public before the read; the hashes above and the bound hashes of tools/diff_check.py and tools/diff_check.json recorded.

## Cost and place

Planned 0.8 USD on the shared B pod session (BETA_PLAN_V2 section 7B); every RunPod run that costs money waits for Seckin's yes (D-1442). Steps: tools/runpod_jobs/rp_diff.py prepare, pack, pick; the lead launches. Workload draft: docs/loop/stages/drafts/b_legalchange_workload_DRAFT_20261213.json. Not packed, not launched.
