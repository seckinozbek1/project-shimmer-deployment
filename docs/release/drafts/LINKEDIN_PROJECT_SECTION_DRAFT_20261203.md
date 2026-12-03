# LinkedIn project section: draft (3 December 2026; D-1346, D-1347, D-1348)

DRAFT ONLY. Nothing here is posted, shared or saved on LinkedIn. The final text is shown to Seckin before it is saved
in the profile's project section (D-1348), and no post or share is made (D-1347). Figures are added only in the
TO_FILL slots once tonight's measurements are recorded; the rest of the text is not rewritten then.
Weak beta figures are not written here (the 1 December rule).

## Title

Shimmer: overseeing language models at the moment of use

## Project description

(About 1,640 characters with the slot names as they stand, about 1,860 with the LoRA line below appended. Count
again once the slots are filled. The project description limit is believed to be 2,000 characters; check it in the
LinkedIn form at the final review.)

> Values placed in a language model through training can weaken under pressure and conflicting instructions in its
> context (Cho et al., arXiv preprint 2026: the advantage of constitutional midtraining attenuates where active
> resistance to in-context pressure or conflict is needed). Shimmer tests a
> different route: oversight from outside the model, at the moment it is used.
>
> Shimmer is an open-source system that reviews documents against rules a person writes down and advises on
> multi-round negotiation drafts. The structure is given to the model explicitly from the start: a party's red
> lines, the sources in the document, and what affects what. Every piece of advice is tied to a reason and a
> source, and a Python check confirms that each quoted passage appears word for word in the document. Python
> decides every check that arithmetic can decide; a model is asked only where Python cannot.
>
> To measure behaviour under pressure, I am building the Shimmer negotiation benchmark. It is designed to ask
> whether advice follows the party's recorded position, respects its red lines, rests on the right article and
> proposal, and quotes the party's own words, with one scoring rule for every system compared. Pass marks are
> written down before a run is scored.
>
> Evidence so far, on development material only: on a 26-item negotiation set the latest versions score 0.56 to
> 0.73 on the automatic measures, 12 to 17 points behind a cloud model; adding CLadder's background sentence did not
> help the bare model (26 of 144 right against 35); on 30 new Corr2Cause items the causal calculator got 4 right and
> none wrong. The full measurement comes in the beta.
>
> Next, I will test whether stating the effects between a party's variables lets the system catch indirect
> breaches of a red line, and whether causal structure can be built from the text itself.

## One line on LoRA and QLoRA (consistent with the website's wording)

> Shimmer's local models are also fine-tuned on labelled examples: Qwen2.5-7B-Instruct, Phi-3.5-mini-instruct and
> Phi-4 have each been trained with a LoRA adapter on a 4-bit quantised copy of the model (the QLoRA method).

If the description runs over 2,000 characters once the slots are filled, this line goes at the end of the
description and the evidence paragraph is shortened, not this line.

## Proposed skills (for the project's "Add skills" list)

LinkedIn's own skill names must be checked in its skill picker at the final review; none was checked on LinkedIn
for this draft (nothing was opened there). Likely status, from the names LinkedIn commonly offers:

| Proposed | Use this name if LinkedIn offers it | Fallback | May not exist as a LinkedIn skill |
|---|---|---|---|
| LoRA | LoRA (Low-Rank Adaptation) | Parameter-Efficient Fine-Tuning | possibly |
| QLoRA | QLoRA | Parameter-Efficient Fine-Tuning, or LoRA alone | likely |
| Fine-tuning | Fine Tuning | Supervised Fine-Tuning | "Supervised Fine-Tuning" possibly |
| Large language models | Large Language Models (LLM) | | no |
| Hugging Face | Hugging Face | Transformers | no |
| LLM evaluation | LLM Evaluation | Model Evaluation | possibly |
| Pre-registration | Research Design | Experimental Design | "Pre-registration" likely |

What each skill rests on in the repository:

- LoRA, QLoRA, fine-tuning: README.md, section "Fine-tuned local models"; `benchmark/baselines/producer_train.py`,
  `auditor_train.py`, `judge_train.py`; `config/final_models.json`.
- Hugging Face: the base models are Hugging Face checkpoints (`unsloth/Qwen2.5-7B-Instruct-bnb-4bit`,
  `unsloth/Phi-3.5-mini-instruct-bnb-4bit`, `unsloth/phi-4-bnb-4bit`), trained with peft and transformers
  (package versions in `config/final_models.json`).
- LLM evaluation: README.md "First results" and "How figures are checked"; docs/RESULTS.md.
- Pre-registration and research design: docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md,
  benchmark/first_tuning_experiment_v1/README.md (27 thresholds frozen before scoring).

## Slots

Filled on 4 December 2026 (CHO_CLAIM, C2, CLADDER, CORR2CAUSE, V1); see docs/release/drafts/CLOSING_CHANGES_20261204.md.
The character count must be taken again at the final review.

If a slot's figure is weak, the slot's clause is removed rather than filled.
