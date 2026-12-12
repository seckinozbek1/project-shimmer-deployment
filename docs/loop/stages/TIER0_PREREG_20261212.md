# General output quality, before and after one small training run: pre-registration (FINAL)

Final as of 12 December 2026, committed before the training launch and the AFTER run; it was the draft of 11 December
(docs/loop/stages/drafts/TIER0_PREREG_DRAFT_20261211.md), moved here by its own commit (git log --follow on this file
names it). It binds the code of commit 69b7da86 (which holds the per-juror comparison of output_quality_jury.py that
section 8 runs) and the files hashed below; a commit cannot name its own hash, so the commit that last changes this
file binds it, together with every commit before it, and git log --follow on this file gives that commit.

Said plainly: this text was finalised after the BEFORE run (tier0-form3-1) and its scores were seen (right 22 of 74,
copying 26). What changed at finalisation is the training data (sections 3 and 6: the second sources the operator
allowed, D-1463, and the trial without his pairs, G-20261212-0120 and D-1467), the hashes of section 2 (a metadata key
rename, nothing scored), the BEFORE jury (section 8: J1), and one primary figure. No scoring criterion, test, level or
threshold changed, and `right` stays as drafted.

The primary figure that changed: the second primary, "does the reason belong to this change", was the jury's (yes only
when both jurors say yes) and is now Phi 4's verdicts alone (section 4), by the lead's ruling, because Mistral Small, the
other juror, wrote the reasons of the OGL training rows and may favour reasons in its own manner. Phi 4's figures on the
earlier BEFORE jury (tier0-jury-1) were seen before this change: they are in docs/loop/private/tier0/jury_before.json,
per juror, and anyone working on the loop could have read them. Whether the question is "not measured" (kappa under
0.4, section 4) is decided by Phi 4's own kappa with the operator's ratings for this reading; while he has not rated,
no kappa can be computed, so by section 4 the question is reported as not measured and only `right` is tested.

What changed after the first BEFORE run, and why (11 December 2026): the reply form, once, to form 2, on the replies to
the TRAINING documents, before any rating and before any decision from the test set. Those replies showed our prompt at
fault: the placeholder words and the CHANGE shape copied into the REASON lines, reasons written in a list above that the
reader dropped, the text lost in being written whole again. The test scores of that first run are known to the lead (the
combined criterion 5 of 20, copying 7) and took no part in the change; that run is not the BEFORE of any comparison.

Form 2's run showed one more fault of ours: its only example was an edit, and all 20 training documents were edited, the
8 clean ones too. Form 3 adds a second example, with nothing wrong, and words both outcomes evenly. The held-out scores of
form 2 were known when this was decided (right 15 of 74, copying 26); the ground for it is the training replies. Form 3 is
the last: whatever it gives is BEFORE, no rating was made before it, and over-editing in it is the model's own.

## 1. The question

Does one small training run make the open model's output on ordinary documents better (for this trial: 131 public pairs,
128 OGL and 3 public corrections, and none of the operator's, section 3; his corrections join the next run):
changes in the right place and sensible, comments sound, each reason tied to its own change? Negotiation is left out. What is measured is the bare writer model in the new output form, not the
whole Shimmer pipeline: no agent, rule or check of the pipeline runs, and no figure here is Shimmer's.

## 2. The documents

`benchmark/baselines/output_quality/documents.json`, split by whole document and by source page, balanced by kind
(policy, procedure, report, terms, letter: four each per set).

- TEST, held out: t01 to t20. Ten are official texts under an open licence, ten are invented and marked "synthetic, test
  only". The operator rates this set. No reply to it, no rating of it and no text of it is used in training, in choosing
  a setting or in choosing an example.
- TRAINING: l01 to l20, all official texts written by people. The operator corrects the worst replies to this set.

Planted faults (`planted.json`) are read by the scoring alone. A planted fault in a training document is there so that there
is something to correct; a training pair never shows the key. For this trial no pair is the operator's: training is on
the 131 public pairs of section 3 (128 OGL, 3 public), the target reply alone; the prompt and the document in it are
masked and never a target. His corrected replies join the next run, trained the same way.

In the test set 13 documents hold a known fault (14 faults; one, in t02, is the source's own slip) and 7 hold none that
is known. An official text counted clean may still hold a slip of its own, so `left_alone` on those four is read with
that in mind.

SHA-256 at this draft: documents.json 573a6fb4b37cf2995acca3ccdbc63c1b8950053d5428b090b9c38a487ffd2e42,
planted.json 63e59b68822f89193968b87e59f5314b09f981afb0abee587bd24496ae57a182,
prompt.json 9522afa9a5adbff0b4a52dd39aa4218d7a4909c72d5f514e4e167118d9b12b97 (form 3),
jury.json 62ee66c433f2932b8af82a7a4184fd22c46109186c26bd2cea13648fb9e195e2.

A second held-out batch, kept apart: `documents_2.json` (55 documents, u01 to u55: eleven of each kind, 30
official texts and 25 invented; 35 with one fault, 19 with none known, and u27, whose source text reads as if words were
missing and which therefore has no value on `right`), key `planted_2.json`, no source page shared with the first batch,
never in training. The comparison is over the 75 held-out documents, 20 and 55 together. The operator rates the first
20 only. Some accepted readings were added to the key after an independent check, before any reply to these 55 was seen. SHA-256: documents_2.json
5d8a9d1f4e77b32a055c5bd073afa4d80d74ffbfc92086c2c9eb1db53bb6cf3d, planted_2.json
5b987a1edb76770a6f34d57eeafbaae473b8e5f2cc87118a34bfe133ada135e1.

SHA-256 at finalisation (12 December 2026): documents.json
9fe1b7f0883c36cd516d0b6d97b3651cb68dd6ea31ba7e7eb2941750d7673b75, documents_2.json
caa7042e44f738c8054f3a900b9ed0e7c4d8856097270c74d9940e2bbedeef6f. They differ from the draft's only by the rename of a
source's metadata key to `license` (5aa74fef, merged at 8d994ced, so that gate check 174 holds): no document text, id,
split, kind or origin changed, and the key files (planted.json, planted_2.json) and prompt.json are unchanged. BEFORE's
prompts hash the same under both (all 95 user_sha256 of tier0-form3-1 match the prompts built now).

## 3. The two runs

BEFORE: the plain open base model (the producer base of config/final_models.json, no adapter of ours), one call per
document, the form of `prompt.json`, the model's own chat template, the frozen decoding policy (no sampling).
AFTER: the same base with the adapter of the small training run, everything else equal: prompts, template, decoding,
machine type (NVIDIA A40, BEFORE's card: launch tier0-form3-1).
One reply per document and run, never asked again.

The training run (tools/runpod_jobs/rp_train.py; every value in config/tier0_training.json) happens in the same launch,
just before AFTER:

- Data (final): the two second sources the operator allowed (D-1463), declared in config/tier0_training.json
  `second_sources`, and none of his own pairs. He ordered in G-20261212-0120 (01:14, through the supervisor; D-1467):
  "C. F2: the 7B trial training run on that public data as soon as B has a first batch and the dry run passes, inside
  the 15 USD package. His post-edits join the next run when they arrive; do not wait for them to start." So this trial
  trains with 0 operator pairs; the floor of 12 counts the pairs of every source together.
  - ogl-planted: 128 rows of tools/output_quality_ogl.py assemble (output/tier0_train/f2/ogl_rows.jsonl, SHA-256
    976bff97ee55b2a6382224fcc15777365cf98662b29fdf7c9cea718d4979a712) from ogl_batch_1.json (183 documents): pages
    under the UK Open Government License v3.0, one fault planted by code, the fix the page's own words, the one-sentence
    reason written by the pinned open model Mistral Small 24B Instruct 2501 (4-bit, revision cb4e166b) on RunPod
    (ogl-reason-2) and kept only when every quote stands in the text; 101 such rows, and 27 clean documents whose row
    is "ANSWER: no change", written by code. 55 were dropped by the checks: 19 more than one sentence, 18 the row does
    not read back, 11 too long, 7 a quote not in the text.
  - public-corrections-d1463: 3 rows of tools/output_quality_public.py (rows_training.jsonl, SHA-256
    53ec46ad3009f1c3f39ea250661f4f12206e01ebce9824b852e17284708b0c9c): a published passage, its published correction
    and the publisher's own reason, all human.
  - No row is a held-out document, by id or by twelve words in a row; no word of a row is Claude's; a writer other than
    a human, the pinned reason model, or code for a no-change row is refused (train_ask.check_file, on the laptop and on
    the pod).
  - The real build (output_quality_train.py build into output/tier0_train/f2/training.json, file SHA-256
    f5c7df61e7d881eec415b924041e4f700df4b257af8f41189a18c32d74166573): 131 pairs, 105 to learn from and 26 set aside;
    27 say nothing needs changing; prompts 263 to 492 tokens, replies 5 to 70, under the 4,096 limit.
- The base of BEFORE, its revision and every file by SHA-256; a LoRA adapter on the 4-bit base: rank 8, alpha 16, dropout
  0.05, AdamW at 0.0001 falling in a straight line to 0, four pairs an update, at most 6 passes, seed 7. This is the
  recipe of our earlier adapter, not tuned here.
- One pair in five, drawn by the seed from all of them (26 of 131: 21 OGL with a reason, 4 OGL no-change, 1 public), is
  set aside and never trained on. After each pass the loss on those is read: the pass with the lowest is kept, and two
  passes without a new lowest end the training. Every one is a training pair; no held-out document is ever read for
  this.
- If no pass beats the untrained model on those, there is no adapter and no AFTER, and the result is "nothing learned".
- The held-out replies are asked for once, after the training is over. One training run; a second one, with any value
  changed, is a new experiment and is reported as one.

## 4. The criteria, each reported apart, never added together

Code (tools/output_quality_set.py): per document 1 or 0, in this order.

| # | Criterion | Passes when |
|---|---|---|
| 1 | answered | the reply can be read |
| 2 | placed | every change stands where it says |
| 3 | applies | the changes it names give exactly the text it wrote (a form 1 reply only) |
| 4 | outside_untouched | no word outside its changes moved (a form 1 reply only) |
| 5 | reason_to_change | every reason names a change that really changes something |
| 6 | change_has_reason | every change has a reason |
| 7 | quotes_in_input | every quoted word stands in the document |
| 8 | not_empty, not_noop, not_overlapping, rejects, comments_anchored | as their names say |
| 9 | right (combined) | 74 of the 75: every known fault put right, or a clean document left alone |
| 10 | fault_fixed, left_alone | the two parts of 9, described only |

How the two awkward replies count, in both runs alike. A reply that cannot be read: 0 on every criterion it could have
been checked on, and no on every reader's question. A reply that changes nothing: on 9 it is 1 on a clean document and 0
on a faulty one; on the checks 2 to 8 it passes with nothing to check, which is counted beside; on the jury's question
it is yes on a clean document (nothing needed a reason) and no on a faulty one. In form 2 Python builds
the text from the CHANGE lines, so 3 and 4 have nothing to check. The lines decide, whatever the ANSWER line says. A change
whose words are not in the document, or stand in it several times, changes nothing and is a miss on 2; on a clean document
it is not "left alone". A REASON that only writes the change again says nothing (5 and 6). Any other reason the reply gives is
shown to every reader and not scored.

Edit F1 against the known right text (tools/neg_alike_score.py) is a lower criterion, printed beside. Excision Score is
not computed: that scorer leaves it out and says why.

Readers: the operator's five questions (right place; reasonable; the comment or addition makes sense; the reason belongs
to this change; the reason is logical), yes or no per document.

- The operator, on BEFORE. Whether he also rates AFTER is his choice: [to fill]. If he does, the two versions of a
  document are shown in two orders he cannot tell apart.
- A jury of at least two open models of different families, neither of the author's family, the same questions, one
  verdict each, blind to which run a reply is from; yes only when all say yes. Models (config/tier0_jury.json, every file
  held to its SHA-256): Phi 4, 14 billion weights, MIT licence, because the repository already pins it; and Mistral Small
  (Instruct 2501), 24 billion, Apache 2.0, because it is the strongest model found of a third family that is open to
  commercial use, needs no account and fits the same 24 GB card. Both in 4 bits. OLMo 2 (7 billion) was passed over: far
  smaller, and its card adds other terms to its licence. A verdict is the model's probability of yes against no as its
  first word, no threshold tuned. The jury reads held-out replies alone; its verdicts choose, weight and correct no
  training data. The two runs are also put side by side, in both orders: a juror prefers one only if both orders say so,
  the jury only if every juror does (described, not tested). Claude may read as a
  comparison and is not counted. Agreement with the operator (kappa, per question) stands beside each jury figure. A
  question whose kappa is under 0.4, or cannot be computed because one side gives one answer only, is reported as not
  measured by the jury. A reply that gives no reason is no on both reason questions, unasked, for both kinds of reader.
- Mistral Small wrote the reasons of the OGL training rows (section 3) and also sits on this jury, which asks "does the
  reason belong to this change". It may favour reasons in its own manner. So every jury figure is reported per juror
  as well as for the jury, and for that question the main reading is Phi 4's figure alone; the jury's (both say yes)
  and Mistral Small's stand beside it. The primary test of section 4 on that question uses Phi 4's verdicts. Nothing
  else changes.
- The jury's control: up to 20 prompts in which a reply carries another document's reason. The right answer is no; each
  juror's share of yes is printed. A juror that says yes to most of them cannot tell.

Primary criteria, fixed now, two: `right` (9), over the 74 held-out documents whose right answer is known, and "does the
reason belong to this change" read from Phi 4's verdicts alone (changed at finalisation from the jury's; see the top of
this file), over the 75 (u27 left out where its reply changes nothing). If that question is not measured by Phi 4's own
kappa with the operator (above), only `right` is tested, still at 0.025. All others are secondary and described, not
tested.

## 5. Statistics

Each primary criterion: the exact two-sided paired sign test over the documents whose value differs between the runs, at
0.025 each (0.05 shared by two). The smallest gain that can count is 7 documents
better and none worse, 9 points (p 0.016). With 2 worse it takes 11 better; with 4 worse (5 percent) 15 better, a gain of
15 points. "Worse" is claimed by the same rule. A true gain of 20 points with 5 percent of the documents made worse would be
shown about 82 times in 100 (with 20 documents, 12 times).

Every criterion: the share before, the share after, the difference paired by document, and a 95 percent interval from
resampling whole documents (10,000 draws, seed 20261211, the same draw for both runs), printed by
`tools/output_quality_set.py compare` beside the sign test's p. The intervals describe; the sign test decides. The input
copied unchanged stands beside every share: it passes every check that has nothing to check and scores 26 of 74 on
`right`. A criterion where no document differs is reported as that.

## 6. What this training can and cannot show

Final (12 December 2026): the trial trains on 131 public pairs and none of his (section 3); the paragraphs below were
written for twenty of his corrections and hold for these with two differences. The pairs teach the form of the OGL and
public rows, a planted slip and a one-sentence reason written by an open model or a publisher, not his taste; a move
toward his own judgement cannot be expected from this run, and his post-edits join the next one. And 27 of the 131
pairs say nothing needs changing, about one in five, so a rise in `right` by changing less stays the first thing to
look for (the warning below).

They can show whether the model takes up the operator's form (a reason per change, quotes copied, no change where none is
needed), since form moves with few examples. They can miss a real gain: one under about 10 points cannot be
shown at all and one under about 20 will often not be; it is then reported as not shown, which is not the same as absent. They cannot show that the model judges better on
kinds of documents outside these five, and nothing here is evidence about negotiation. Thirty-five of the 75 held-out documents are
invented and their faults are plain: `right` there is easier than real work. A model trained on one person's
corrections moves toward that person's taste; the jury is not trained on it and is the check on that.

A warning about the first criterion, written before any training: BEFORE is right on 22 of 74, and a model that never
changes anything would be right on 26. The operator will often answer that nothing needs changing, so a trained model can
rise on `right` by giving up. So beside `right` stand, always: fault_fixed (BEFORE 16 of 48), left_alone (6 of 26) and how
many replies change nothing. A rise in `right` with fault_fixed at 16 or lower is reported as "it changes less", never as
"it reviews better".

A hundred and five pairs to learn from and twenty-six to stop on is still a practice run: another seed, or other pairs
set aside, could give another result, and no interval here holds that noise.

The faithfulness test (tools/output_quality_faith.py: does the change go when the words it cites go?) is a separate paid
run, reported beside and not part of this comparison.

## 7. What would stop it

A document of the test set found in training; a reply file whose prompt hashes differ from section 2; another card type;
a change of the form between the two runs; a criterion added after the AFTER replies were seen. Each stops the claim, and
the figures are then reported as description only.

## 8. The exact analysis

R1 and R2 are the replies.jsonl of BEFORE (tier0-form3-1) and AFTER as fetched.

J1 is a new BEFORE jury run: rp_jury.py prepare --from W --before R1 (the five questions on BEFORE and the controls),
on the same card as tier0-jury-1, with the same jurors and jury.json, and on the same code that will judge AFTER; V1 its
verdicts. It replaces tier0-jury-1 because the page that renders what a juror reads was rewritten after that run
(511eae2d: each change is now shown with the neighbouring words it quotes): 41 of the 325 prompts the jury would now be
asked about R1 (40 of the 305 questions, 1 of the 20 controls) differ from the ones tier0-jury-1 answered, so its
verdicts would be refused as verdicts on another text, and the jury on BEFORE and AFTER must read one rendering. The
rendering code is pinned: tools/output_quality_page.py SHA-256
7ec2a1987b10fc47d8359f7af501a1fe722bb9b136f4e09d61e45e9b10ca44d4 (with jury.json above); a different hash at the AFTER
jury stops the claim (section 7). tier0-jury-1's verdicts are kept and not read for this comparison.
V2 is the verdicts of the second jury launch (rp_jury.py prepare --from W --before R1 --after R2: the five questions on
AFTER, the controls and the pairs), same card, same code. In this order, each once, nothing chosen in between:

    py -3.12 -X utf8 tools/output_quality_train.py same --before R1 --after R2
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R1 --split held_out --out BEFORE.json
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R2 --split held_out --out AFTER.json
    py -3.12 -X utf8 tools/output_quality_set.py compare --before BEFORE.json --after AFTER.json --out COMPARE.json
    py -3.12 -X utf8 tools/output_quality_jury.py score --replies R1 --verdicts V1 --out J1.json
    py -3.12 -X utf8 tools/output_quality_jury.py score --replies R2 --verdicts V2 --out J2.json
    py -3.12 -X utf8 tools/output_quality_jury.py compare --before J1.json --after J2.json --out JCOMPARE.json
    py -3.12 -X utf8 tools/output_quality_jury.py pairs --before R1 --after R2 --verdicts V2 --out PAIRS.json

(--ratings OPERATOR.json on the score lines, and --operator on the set's, once his answers exist.) The first line must
pass (the same prompts, in the same rendered form), or section 7 applies. The two primary figures are the sign tests of
`right` in COMPARE.json and of "reason_belongs, phi-4 alone" in JCOMPARE.json (section 4); the jury's and Mistral
Small's reason_belongs stand beside it. The twenty training documents'
replies are scored with --split training and printed apart as what the model learned from, never as a result.
