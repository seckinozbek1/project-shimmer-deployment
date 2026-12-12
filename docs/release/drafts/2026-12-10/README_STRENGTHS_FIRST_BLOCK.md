**What "Shimmer" means from 2 December 2026.** Shimmer is the quote-checked system: the review pipeline, a
Python check that each finding's quotes appear word for word in the document, and the bare open model's
answer where no finding passes that check. One setting chooses it (`system` in `config/shimmer_system.json`).
On the three sets it was chosen on, it is slightly above the bare model on SciTab and level with it on ContraDoc
and SEM-TAB; part of its answers are the bare model's, and since those sets chose it, confirmation comes from items
not used yet. For now the two parts run side by side and are combined after both ran: a single review run from the
launcher or the desk is the pipeline part only. Plain Shimmer, the pipeline alone, is kept as a frozen baseline for
reproducing earlier figures. Details: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md).

**Status: research preview, version 0.9.0 (3 December 2026), tag `v0.9-preview`.** The code is frozen for public
reading; the beta runs the final tests, and 1.0 follows. The earlier freeze v1.0-alpha (22 November 2026, named
under an older scheme) is kept as the tag `v1.0-alpha-freeze-f`. The full code check ran on commit `935d6673` (636
checks: 619 passed, 6 skipped, 11 known failures); the public snapshot was exported later and differs from it in
105 files, 10 of them code, configuration or version files.

## First results

- On 40 negotiation items not used before, Shimmer found conflicts more often than the open model it builds on
  (0.643 against 0.480), and its advice matched the next round more often (0.462 against 0.404, a gain whose 95
  percent range stays above zero).
- With the coherence fixes, Shimmer's negotiation advice cites the party's own position in 0.733 of proposals,
  against 0.283 for the bare model: within the project's target of 10 points of the cloud model.
- In a blind paired reading, Shimmer's C3 and C1 advisors were preferred over the bare model for one coherent piece
  of advice (0.65 and 0.62 against 0.22).
- The causal calculator got 4 of 30 new Corr2Cause items right and none wrong; the bare model got none right.
- On the November sets: 7 of 8 ContraDoc documents right, 11 of 13 answered SciTab claims right, negotiation
  conflict 0.955.

These are development and validation figures; the final tests run in the beta. Each figure names its Shimmer
version, and figures from different versions are never combined or compared. The bare model is the open model
Shimmer builds on, asked directly; the cloud model is a large Claude model. Both are references, not Shimmer.
Sources and conditions: [docs/RESULTS.md](docs/RESULTS.md).

### On items not used before

| Task | Items | Shimmer version | Shimmer | Bare model | Cloud model |
|---|---|---|---|---|---|
| Negotiation: conflict (M1) | 40 synthetic, 3 Dec | quote-checked, before the fix, `87541262` | 0.643 | 0.480 | 0.923 |
| Negotiation: advice matches the next round (M4) | same | same | 0.462 | 0.404 | 0.532 |
| Negotiation: open point (M10) | same | same | 0.322 | 0.332 | 0.518 |
| Contradictions (ContraDoc) | 14 documents, 3 Dec | quote-checked new Shimmer, `35ecbe91` | 6 right | 6 right | 8 right |
| Contradictions (ContraDoc) | 8 documents, 21 Nov | plain, alpha `f1d58f93` | 7 right (0.875) | not reported | not run |
| Table claims (SciTab) | 15 claims, 21 Nov | plain, alpha `f1d58f93` | 11 of 15 (0.733, unanswered counted as wrong) | not reported | not run |
| Negotiation: conflict | 31 synthetic, 21 Nov | plain, alpha `f1d58f93` | 0.955 | no figure | not reported |
| Negotiation: open point / stance | 20 of those | plain, alpha `f1d58f93` | 0.407 / 0.330 | no figure | 0.381 / 0.295 |

- **40 negotiation items.** Shimmer minus the bare model (95 percent range): M1 +0.163 (0.101 to 0.224), M4 +0.058
  (0.007 to 0.124), M10 -0.010 (-0.036 to 0.002). Scored alike on every arm, the M1 gain is +0.017 (-0.021 to
  0.055): most of it comes from a scoring step applied to Shimmer. M4 and M10 measure prediction of the next round.
  Claude models wrote and labelled the items, and the cloud model is Claude too. On 13 to 16 percent of rows
  Shimmer's answer is the bare model's. The pre-registered reading is "indicator only".
- **14 ContraDoc documents.** Shimmer and the bare model got 6 right each, the cloud model 8. The set is unbalanced:
  always giving the most common answer scores 13 of 14. "New Shimmer" carries the ContraDoc fixes of 3 December.
- **21 November.** SciTab: 11 of the 13 answered claims were right (0.846), read again after a fault in the code
  that reads answers was fixed; the coverage rule was loosened for this set after the result was seen. ContraDoc:
  answering "no contradiction" every time scores 0.75 on this set (p 0.249 against chance). The bare model left 120
  of 197 negotiation proposals unanswered, so it got no figure under the rule then in force. Open point and stance
  are within the range of chance.
- **How Shimmer was chosen.** On SciTab (118 claims) the quote-checked system is slightly above the bare model
  (two-class macro-F1 0.763 against 0.743, +1.99 points, range 0.09 to 5.28); on SEM-TAB (409 statements) +1.02
  points (range -0.55 to 2.60); on ContraDoc (60 documents) level. These sets chose it after their results were
  seen, so they do not confirm it.

### Development results

Each fix was chosen after earlier results were seen, so these steps guide development; some ran on new items.
Details: [docs/RESULTS.md](docs/RESULTS.md#development-results-december-2026).

**Negotiation advice (dev36, 26 items).** Every Shimmer arm is above the bare model on conflict (by 21 to 27 points)
and on citing the party's own position (by 11 to 45 points). These runs switch on advisor features that are off as shipped: a position block per
proposal, red lines as a hard rule and, in C1 to C3, one strategy line with linked reasons.

| Arm | Conflict (scored alike for every arm) | Follows own position | Cites own position |
|---|---|---|---|
| Before the coherence fixes, `814ce7f8` | 0.617 | 0.625 | 0.392 |
| C1, `8b0e1adb` | 0.575 | 0.575 | 0.717 |
| C2, `ce57a0e1` | 0.558 | 0.583 | 0.683 |
| C3, `12166d2b` | 0.558 | 0.558 | 0.733 |
| Bare model | 0.350 | 0.500 | 0.283 |
| Cloud model | 0.783 | 0.792 | 0.833 |

"Cites own position" is the share of proposals where the party holds a position and the advice cites it. C3 meets
the project's target of no more than 10 points behind the cloud model on it; on the other scores the latest
versions, C2 and C3, are 15 to 23 points behind. Each arm's own pre-set pass lines are in RESULTS.

In a blind paired reading on 10 December, readers saw every pair of answers side by side and judged five criteria:
(a) one coherent piece of advice, (b) logical, (c) strategic, (d) right source, (e) reasonable rationale. C3 and C1
lead the local arms on (a); the cloud model leads overall. Scores rank answers against the other five arms (0.5 =
even). It is a development reading beside the earlier single-answer readings; the arms ran under different
prompts, and the readers are Claude Opus, the same family as the cloud model.

| Paired reading: score against the other five arms (0.5 = even) | Cloud | C3 | C1 | C2 | Before the fixes | Bare |
|---|---|---|---|---|---|---|
| (a) one coherent piece of advice | 0.82 | 0.65 | 0.62 | 0.43 | 0.27 | 0.22 |
| (e) reasonable rationale | 0.92 | 0.48 | 0.48 | 0.34 | 0.43 | 0.35 |

**Causal questions.** The causal calculator (a model writes out the causal fields, Python computes the answer, and
it declines when it cannot) got 4 of 30 new Corr2Cause items right and none wrong, declining the other 26; the
bare model got none right. On CLadder the earlier rationale wording did better than the new one (7 right against
3 on the same 20 items). No cloud model ran on the causal sets. CLadder with its background sentence is reported on
its own and never beside the registered CLadder result, where the graph is withheld.

## How figures are checked

Unanswered items count as wrong, and that full-coverage figure is reported for every arm (since 2 December 2026;
earlier figures used a 5 percent coverage rule, named where it applies). A label-permutation test
(`tools/chance_test.py`) is reported where it was run. Confidence thresholds are fixed before the measurement they
govern; one chosen afterwards is labelled so. A proxy reading, such
as the model's most likely answer read from saved probabilities, is labelled and never reported as the system's own
figure. Rules and their origin: [docs/LESSONS.md](docs/LESSONS.md).

## Fine-tuned local models

Two of Shimmer's local models carry LoRA adapters trained on labelled examples, each on a frozen 4-bit quantised
copy of the model (the QLoRA method): Qwen2.5-7B-Instruct (the producer, the main reading agent) and
Phi-3.5-mini-instruct (the auditor, with a four-class classification head). Both adapters use rank 8, alpha 16 and
dropout 0.05 on NF4 bases, and the producer's loss is computed on the answer tokens only. The producer's checkpoint
168 and the auditor's checkpoint 896 are pinned by hash in `config/final_models.json`. Phi-4 (the judge) runs
without an adapter as shipped. Phi-4 adapters were trained in development: on 1 December 2026 one by supervised
fine-tuning, and a reinforcement-learning (GRPO) adapter from it
([its pre-registration](docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md)). The training scripts are
`benchmark/baselines/producer_train.py`, `auditor_train.py` and `judge_train.py`.

Pass marks are set before a tuning run is scored: 27 thresholds in
`benchmark/first_tuning_experiment_v1/README.md`, the producer's selection gates in
`tuning/producer_v3/experiment.json` (frozen in `freeze.json`), the judge's bar in `docs/loop/stages/C_BAR.md`,
and the Phi-4 adapter's pre-registration. The results, as recorded, all on development data:

- Phi-4 adapter of 1 December 2026: 0.8583 accuracy on 247 SEM-TAB table statements outside Shimmer, against
  0.7895 for plain Shimmer, the earlier system
  ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Inside quote-checked Shimmer, on
  218 statements, its first reading was ruled not valid by its own rule (43 of 47 tables completed, and the reply
  records did not carry the adapter's identity) and showed no gain (0.8578 with it, 0.8624 without); the judge
  ships without it until a valid reading.
- Phi-4 judge: one of two checkpoints in its second attempt passed its pass marks in an in-sample reading; on
  SciTab it stayed below the bare model with reasoning (LESSONS, L-11).
- Producer: checkpoint 168 is pinned; a later attempt on its recipe missed one pass mark as written
  ([docs/loop/LESSONS.md](docs/loop/LESSONS.md), L-12).
- Auditor: checkpoint 896 is pinned; its quality gates are recorded as not passed (`config/final_models.json`).
