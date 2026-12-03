# README update for the research preview, v0.9-preview (draft; apply in a separate commit after the gate)

## 1. Replace the "Status" paragraph with

**Status: research preview (3 December 2026), version 0.9.0, tag v0.9-preview, commit 935d6673a62369771a1ba5000c6caecbb8af5d3f (the public snapshot commit differs from the internal one: TO_FILL(public commit after the push)).**
The research preview is a freeze of the code, not a release that reached its targets; the beta measures the finished system on every test, and 1.0 follows. v1.0-alpha (22 November 2026) is kept as frozen as v1.0-alpha-freeze-f. Release note: docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md (draft). The verify gate at the release commit: 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds (rented A10, 63 minutes).

## 2. Add one bullet to the opening list

- The negotiation advisor's coherent variant (a strategy line, linked reasons, assembled into one document per item by Python) is built and off as shipped; its development figures name the commit they were run at.

## 3. First results table: add rows (newest first; each with its version column)

| Task | Set | Shimmer | Shimmer version | Bare model / cloud model (references only) |
|---|---|---|---|---|
| Negotiation advice | dev36 development set, 26 items, rerun C3 (cause-study wording fix) | (a) 0.558, (b) 0.558, (d) 0.733; its blind-reading pass lines (logical at least 9, reasonable rationale at least 6 of 26) were not met; its guards held (no red-line accepts, (d) above 0.65) | new Shimmer C3 | as for C1 |
| Negotiation advice | dev36 development set, 26 items, rerun C2 | (a) 0.558, (b) 0.583, (d) 0.683; its pass line asked (d) at least 0.70, so it was not held | new Shimmer C2 `ce57a0e1` | as for C1 |
| Negotiation advice | dev36 development set, 26 items, coherent advice C1 | (a) 0.575, (b) 0.575, (d) 0.717, (g) 0.177; development bar not met | new Shimmer C1 `8b0e1adb` | B1 (a) 0.350, (d) 0.283; cloud (a) 0.783, (b) 0.792, (d) 0.833 |
| Negotiation advice | dev36 development set, 26 items, before the fix | (a) 0.617, (b) 0.625, (d) 0.392 | new Shimmer `814ce7f8` | as above |
| Causal reasoning (CLadder) | dataset's background sentence added to the input, 144 items | not measured (the causal calculator's smoke check failed) | development step | bare model 26 of 144 right (0.181) against 35 of 144 (0.243) on the old input; it answered fewer items (no answer 89 to 106, exact paired p 0.016) and was not more accurate (p 0.20); cloud not measured |
| Causal reasoning (Corr2Cause) | development step, fix2, 30 items never read before | causal calculator 4 right, 0 wrong, 26 no answer; quote-checked Shimmer 4 right | development step, not a registered result, not release code | bare model 0 right (no answer on all 30); cloud not measured |
| Causal reasoning | development step, constrained decoding (E fields) | no separate result recorded in this release | development step of D-1325, not a registered result, not release code | not measured |
| Causal reasoning | development step, fix1 (E fields) | causal calculator 12 of 60 right on CLadder and 12 of 60 on Corr2Cause; quote-checked Shimmer 20 and 13 (interim form faults: 16 of 25 CLadder, 14 of 24 Corr2Cause) | development step of D-1313, not a registered result, not release code | cloud not measured |

Under the table add: "Blind reading of the dev36 answers (three readers, majority, yes of 26: one coherent advice, logical, strategic, right source, reasonable rationale): C1 25, 5, 16, 13, 4; before the fix 0, 13, 0, 19, 6; B1 0, 9, 0, 9, 4; cloud 0, 23, 9, 20, 12. C1 gives one coherent advice far more often but is judged less logical and less often on the right source than before the fix. A later reading of the same kind (yes counts of 26: coherent, logical, right source, reasonable rationale): C3 26, 4, 11, 4; C2 23, 5, 9, 4; before the fix 12, 10, 19, 6; and from the reading before it, cloud model 24, 22, 15, 12 and bare model 23, 6, 6, 4. The readers drift a lot between readings (the before-fix arm's coherence moved from 24 to 12), so a sturdier paired reading is planned for the beta. On the automatic scores Shimmer is 12 to 17 points behind the cloud model; the project's line is at most 10 points behind."

Keep the sentence "Figures from different Shimmer versions are not compared." and the line that no figure shows accuracy on unseen documents.

## 4. Where the text on the pending items changes

- "Shimmer found none of the negotiation pilot's 12 conflicts. The cause is found and a fix is built; it is not measured yet." becomes: "The fix was measured on the 26-item dev36 set (C1 `8b0e1adb`); the development bar was not met. The reruns C2 and C3 did not pass their pass lines either and are reported as they are." Applied in README.md.
- Citation line stays: `VERSION` now reads 1.0.0b1.

Language review of this README (#341) comes after this text: Fable reads, a non-Fable model fixes, public text only through the existing public push rule.

## 5. Add a section on the fine-tuned local models (D-1346, D-1348)

Place it in README.md as its own section, after "How figures are checked" and before "Where to start". The wording follows the website's LoRA text. Applied in README.md. Every path and figure below was checked in the repository on 3 December 2026; the sources are listed after the text and are not part of the README.

Text:

> ## Fine-tuned local models
>
> Shimmer's local models are also fine-tuned on labelled examples. Qwen2.5-7B-Instruct (the producer, the main
> reading agent), Phi-3.5-mini-instruct (the auditor, a LoRA with a four-class classification head) and Phi-4 (the
> judge) have each been trained with a LoRA adapter on a frozen 4-bit quantised copy of the model (the QLoRA
> method). The producer and auditor adapters use rank 8, alpha 16 and dropout 0.05 on NF4 bases, and the
> producer's loss is computed on the answer tokens only. The training scripts are
> `benchmark/baselines/producer_train.py`, `auditor_train.py` and `judge_train.py`. On 1 December 2026 a
> further Phi-4 adapter was trained by supervised fine-tuning, and a reinforcement-learning (GRPO) adapter was
> then trained from it ([its pre-registration](docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md)). The producer's
> checkpoint 168 and the auditor's checkpoint 896 are pinned by hash in `config/final_models.json`.
>
> Pass marks are set before a tuning run is scored: 27 thresholds in
> `benchmark/first_tuning_experiment_v1/README.md`, the producer's selection gates in
> `tuning/producer_v3/experiment.json` (frozen in `freeze.json`), the judge's bar in `docs/loop/stages/C_BAR.md`,
> and the Phi-4 adapter's pre-registration. The results, as recorded:
>
> - Producer: a later training attempt on checkpoint 168's recipe did not meet one of its pass marks as written
>   ([docs/loop/LESSONS.md](docs/loop/LESSONS.md), L-12).
> - Auditor: checkpoint 896 is pinned with its quality gates recorded as not passed (`config/final_models.json`).
> - Phi-4 judge: of two checkpoints in its second attempt, one passed its pass marks in an in-sample reading; it
>   stayed below the bare model with reasoning on SciTab (LESSONS, L-11).
> - Phi-4 adapter of 1 December 2026, development data: outside Shimmer, 0.8583 accuracy against 0.7895 for plain
>   Shimmer on 247 SEM-TAB table statements
>   ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Loaded inside Shimmer, its
>   first pre-registered reading was ruled not valid by its own rule: 43 of 47 items completed, and the reply
>   records did not carry the adapter's identity. A valid reading inside Shimmer is not measured in this release.
>
> No adapter result here is a claim about unseen documents.

Sources checked (not for the README):

- Recipe rank 8, alpha 16, dropout 0.05: `RECIPE` in producer_train.py and judge_train.py; `tuning/auditor_final/canonical_adapter/adapter_config.json` (base unsloth/Phi-3.5-mini-instruct-bnb-4bit, r 8, alpha 16).
- NF4: `tuning/producer_v3/experiment.json` (bnb_4bit_quant_type nf4, double quantisation true); `config/final_models.json` auditor runtime quantization NF4. Double quantisation is recorded for the producer only, so the README text does not claim it for all three.
- Answer-token loss: producer_train.py RECIPE ("answer tokens only, prompt masked").
- Four classes: docs/fix/AUDITOR_CLASSIFIER_LORA_STABILIZATION.md (four-class cross-entropy); head file pinned in config/final_models.json.
- Phi-4 base: config/agent_registry.json (unsloth/phi-4-bnb-4bit); LESSONS L-3 and L-11; DECISIONS D-292.
- Phi-4 adapter of 1 December, SFT then GRPO from it: docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md (training record: "sft saved", GRPO "saved" at 52 steps, GRPO starting from adapter_sft). Its recipe file tools/adapter_lora/adapter_train.py (rank 16, alpha 32, reward computed in Python) exists on disk but is untracked in git, so the README neither cites it nor states its rank or reward.
- 0.8583 and 0.7895 on 247: ADAPTER_IN_SHIMMER_PREREG_20261202.md section 1. "Not valid": DECISIONS D-1172 (outcome word 1, 43 of 47 below 95 percent, reply records without the adapter identity); figures of that run (Result 2026-12-02 13:21) are left out under the 1 December rule because the run is not valid.
- Auditor flag: config/final_models.json `limitations.quality_gates_passed: false`. The note cited LESSONS L-10 for this; L-10 records an earlier auditor training attempt (macro-F1 margin .047 against .05 required), not this flag.

Dropped from the reference note (not verified, or wrong as worded):

- "rank 8, alpha 16 ... the same for all three models": the Phi-4 adapter of 1 December uses rank 16, alpha 32 (in an untracked file), so the recipe is stated for the producer and the auditor only.
- "NF4, double quantisation" for all three: double quantisation is recorded only for the producer.
- "The Qwen2.5-7B-Instruct run did not meet all of its frozen pass marks (L-12)": L-12 is a later attempt on checkpoint 168's recipe, failing one condition as written; reworded to say that.
- "Its test inside Shimmer was still running": it finished on 2 December and was ruled not valid (D-1172).
- "27 thresholds frozen before any training": the file says the thresholds are frozen and prospective; "before any training" is not in it, so the text says "set before a tuning run is scored".
- XLM-R: a separate project, not written into Shimmer.
