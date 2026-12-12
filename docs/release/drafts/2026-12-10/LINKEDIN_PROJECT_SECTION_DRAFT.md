<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1403, D-1348). Nothing is posted, shared or saved on LinkedIn.
Replaces docs/release/drafts/LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md. Sources: SOURCES.md.
The description below is the text to paste; its character count is in SOURCES.md. His existing LinkedIn slide
posts are not touched (D-1415 item 2). This comment block is removed before use.
-->

## Title

Shimmer: checking language-model advice at the moment of use

## Project description

Shimmer is an open-source system I am building that reviews documents against rules a person writes down and
advises on negotiation drafts, on open-weight models. Its checks sit outside the model: Python decides whatever
arithmetic or a field can decide, and anything a model wrote unchecked stays marked. A quote check keeps a finding
only if its quotes appear word for word, else it uses the bare model's answer; for now it is applied after both have run.

The idea: training can make a model's values more durable, but Cho et al. (2026) find that this advantage
attenuates after supervised fine-tuning where the model must resist pressure or conflict in its context. Whether
checks at the moment of use can complement training is still a hypothesis.

First results, on 40 synthetic negotiation items not used before: Shimmer's advice matched the next round more often
than the bare open model it builds on (0.462 against 0.404), a cloud model more often still (0.532). This measures
prediction, not advice quality; the pre-registered reading is "indicator only", and on 13 to 16 percent of rows
Shimmer's answer is the bare model's. Claude models wrote and labelled the items, and the cloud model is Claude too.
On 14 new contradiction documents no arm differed (6 of 14 right for Shimmer and the bare model, 8 for the cloud),
and all scored below always giving the most common answer. Development versions of the advisor remain 10 to 23
points behind the cloud model.

Research preview 0.9.0 is out; the beta runs the final tests.

Two of the local models carry pinned LoRA adapters trained on 4-bit copies (QLoRA).

## Proposed skills (check each name in LinkedIn's skill picker at the final review)

| Proposed | Use this name if LinkedIn offers it | Fallback |
|---|---|---|
| LoRA | LoRA (Low-Rank Adaptation) | Parameter-Efficient Fine-Tuning |
| QLoRA | QLoRA | LoRA |
| Fine-tuning | Fine Tuning | Supervised Fine-Tuning |
| Large language models | Large Language Models (LLM) | |
| Hugging Face | Hugging Face | Transformers |
| LLM evaluation | LLM Evaluation | Model Evaluation |
| Research design | Research Design | Experimental Design |
