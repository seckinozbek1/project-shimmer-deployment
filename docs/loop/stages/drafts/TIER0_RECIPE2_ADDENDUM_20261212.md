# Tier 0 recipe 2: addendum to TIER0_PREREG_20261212.md (DRAFT, not ratified, nothing launched)

Written 12 December 2026, before any recipe 2 run. It changes one value of the trial (tier0-train-2, D-1474, D-1475)
and keeps everything else of the pre-registration as it stands. Under section 3 a second training run with any value
changed is a new experiment and is reported as one: this is that experiment.

## 1. What the trial showed, and what the code says about why

D-1475 named a likely cause to be tested: "the training targets are the whole document text". The code refutes it.

- The target is the change list the run-time form asks for, not the document. In output/tier0_train/f2/training.json
  every one of the 131 targets is either `ANSWER: no change` (27) or CHANGE, REASON lines ending `ANSWER: edit` (104);
  none is a document text. The prompt (document included) is masked; the loss is on the reply alone
  (tools/runpod_jobs/train_ask.py encode).
- Copy share, whitespace tokens: the targets hold 2,892 words against 14,965 in the documents. Words copied from the
  document inside the CHANGE lines (the quoted wrong words, 170, and the unchanged words of the right side, 65) are 8.1
  percent of the target. Reason words that also stand in the document are another 19.7 percent; the fixed frame
  (CHANGE:, ->, REASON:, ANSWER: ...) 20.8 percent. The model is not trained mostly on copies.
- What the code does show: each group's loss was the plain mean of its pairs' losses, each pair's loss the mean over its
  own reply tokens. A pair's tokens therefore weigh 1 over its reply length. `ANSWER: no change` is 7 tokens (the pinned
  Qwen tokenizer, end of turn included); a change reply about 49. The first reply token is the one choice between a
  change and no change. Over the 105 pairs learned from, 23 no-change pairs carry 66 percent of that token's total weight
  (82 change pairs, 34 percent), although they are 22 percent of the pairs. The AFTER replies match that lean: 70 of 95
  were `ANSWER: no change` (BEFORE 14), 59 of the 75 held-out documents returned unchanged.
- How far this is known: the loss-weighting cause is inferred from the code and the token counts above; it is untested.
  No run has changed the weighting alone. Recipe 2 was chosen after the trial's results (D-1474, D-1475) were seen, not
  before. This run is the test of the cause: if the lean toward no change stays with per_token, the cause is elsewhere.

## 2. What changes

One value: `recipe.loss_weighting` in config/tier0_training.json, absent as shipped (the trial's "per_row"), set to
"per_token" for this run. Each reply token of a group then weighs alike (the group's loss is the sum of its pairs'
losses each times its reply length, over the group's reply tokens), and the set-aside loss for the early stop is weighed
the same way. The decision token then counts once per pair, so the no-change share of it is the pairs' own 22 percent.

Not changed: the 131 pairs and their targets, the set-aside draw (seed 7), LoRA and optimiser values, the passes and the
early stop rule, the base and its hashes, the prompt form (benchmark/baselines/output_quality/prompt.json), the
held-out set, the jury and its pinned rendering. The value in force is written into the run's training/config.json and
training/result.json (`loss_weighting`). Built and proven on fixtures by tools/output_quality_train_checks.py (the
gradient and the set-aside loss each equal the weighted ones, the trial's weighting unchanged when the key is absent,
an unknown value refused, the value recorded).

Not chosen: masking the loss to the changed spans (the copied part is 8 percent and the quoted wrong words are what
places a change, so masking them teaches nothing useful); rebalancing pairs (to bring the decision weight to the pairs'
share under the old weighting, about 20 of the 23 no-change pairs learned from would have to go, losing data to undo a weighting).

## 3. The same held-out set and analysis

Every line of section 8 of the pre-registration carries over unchanged, with recipe 2's replies (R3) in place of the
trial's AFTER (R2) and its jury verdicts (V3) in place of V2. In full:

The 75 held-out documents of section 2. R1 is BEFORE (tier0-form3-1) as fetched; J1 and its verdicts V1 are
tier0-jury-j2, the BEFORE jury run section 8 named, kept and not rerun. R3 is the recipe 2 run's replies.jsonl as
fetched. V3 is the verdicts of a new jury launch (rp_jury.py prepare --from W --before R1 --after R3: the five questions
on R3, the controls and the pairs), on the same card as tier0-jury-1, the same jurors and jury.json, and the pinned
rendering (tools/output_quality_page.py SHA-256 7ec2a1987b10fc47d8359f7af501a1fe722bb9b136f4e09d61e45e9b10ca44d4); a
different hash stops the claim (section 7). In this order, each once, nothing chosen in between:

    py -3.12 -X utf8 tools/output_quality_train.py same --before R1 --after R3
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R1 --split held_out --out BEFORE.json
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R3 --split held_out --out AFTER_RECIPE2.json
    py -3.12 -X utf8 tools/output_quality_set.py compare --before BEFORE.json --after AFTER_RECIPE2.json --out COMPARE_RECIPE2.json
    py -3.12 -X utf8 tools/output_quality_jury.py score --replies R1 --verdicts V1 --out J1.json
    py -3.12 -X utf8 tools/output_quality_jury.py score --replies R3 --verdicts V3 --out J3.json
    py -3.12 -X utf8 tools/output_quality_jury.py compare --before J1.json --after J3.json --out JCOMPARE_RECIPE2.json
    py -3.12 -X utf8 tools/output_quality_jury.py pairs --before R1 --after R3 --verdicts V3 --out PAIRS_RECIPE2.json

(--ratings OPERATOR.json on the score lines, and --operator on the set's, once his answers exist.) The first line must
pass (the same prompts, in the same rendered form), or section 7 applies. The two primary figures are the sign tests of
`right` in COMPARE_RECIPE2.json and of "reason_belongs, phi-4 alone" in JCOMPARE_RECIPE2.json (section 4); the jury's
and Mistral Small's reason_belongs stand beside it. As section 4 says, if "reason belongs" is not measured by Phi 4's
own kappa with the operator (under 0.4, or not computable), only `right` is tested, still at 0.025. The twenty training
documents' replies are scored with --split training and printed apart as what the model learned from, never as a
result. BEFORE.json and J1.json must equal the ones in output/tier0_train/analysis_20261212/ (they are scored again on
the same inputs; a difference stops the claim). The trial's AFTER (R2) is described beside, never the comparison that
decides.

## 4. The claim, and a separate go line, both fixed before any run

The claim is section 5's, unchanged: recipe 2 reviews better than BEFORE only if the exact two-sided paired sign test
finds it better at 0.025 on each primary (`right`, and "reason belongs" by Phi 4 alone, subject to the kappa condition
above); "worse" is claimed by the same rule. Nothing else is reported as the claim.

A go line for the larger run, new, written after the trial's results were seen and therefore never reported as the
claim: the larger 7B training on this recipe may be proposed only if all three hold:

1. `right` (74 documents) is not worse than BEFORE: the section 5 sign test does not find it worse at 0.025.
2. "Reason belongs", Phi 4 alone, is not worse than BEFORE by the same test.
3. `right` after is above copying the input: more than 26 of 74.

Beside it, always, as section 6 asks: fault_fixed (BEFORE 16 of 48), left_alone (6 of 26) and the number of replies that
change nothing (BEFORE 14 of 95). A pass with fault_fixed at 16 or lower is reported as "it changes less", never as
"it reviews better". A failure stops this recipe; the next one (his corrections, more pairs) is a new addendum.

## 5. Launch outline (not launched; Seckin's yes first, D-1442)

- Build: `tools/output_quality_train.py build` with the same --second rows as f2 and the recipe key set, a new training
  file beside f2 (its SHA-256 differs only by the recipe); dry-run first, it prints the loss weighting.
- Training and AFTER replies: rp_train.py, same_card_as tier0-form3-1 (NVIDIA A40), the code at the commit of this
  change. The trial took 19 minutes from launch to close (06:22 to 06:41 UTC, 12 December), 340 seconds of it training,
  and cost 0.19 USD. Minutes 40 (twice the measured time), cap the worst case at the live price, about 0.45 USD.
- Jury on AFTER: rp_jury.py prepare --from W --before R1 --after R3, same A40 as tier0-jury-1, cap as tier0-jury-after-1
  (0.69 USD), about 0.15 USD spent last time.
- Together about 1 USD at the caps, about 0.35 USD expected.
