# Medium article: skeleton draft (3 December 2026; D-1342, D-1343, D-1346, D-1347)

DRAFT ONLY, not published. It follows docs/release/drafts/NARRATIVE_SKELETON_20261203.md (problem, thesis, measure,
evidence, direction). Figures go only into the TO_FILL slots once tonight's measurements are recorded; the rest of the
text is not rewritten then (D-1347). Weak beta figures are not written here (the 1 December rule). The literature
section waits for docs/release/drafts/MEDIUM_LITERATURE_20261203.md, which a separate helper is writing; every
citation must match what the source itself says, checked against the source (D-1343).

Notes in square brackets are for the writer and are removed before publication.

---

## Title (choose one)

- Oversight at the moment of use: what a negotiation benchmark shows about keeping language models on their rules
- Values trained into a model weaken under pressure. Can oversight from outside the model hold them?

## Subtitle

An open-source system that gives the model its structure up front, ties every piece of advice to a source, and
measures what happens under pressure.

## 1. The problem

[One paragraph. Training can place values in a model, but those values can weaken under in-context pressure and
conflicting instructions. Source: Cho et al., "Constitutional Midtraining: Content Presence Drives Alignment Gains",
arXiv:2607.26654, July 2026 (Oxford CS, Institute for Ethics in AI); cited as a preprint, since no page found
confirms the AAAI-27 venue. State only what the paper itself says.]

Cho et al. report that constitutional midtraining made alignment more durable, but that "this durability did not
extend to settings that required active resistance to in-context pressure or conflict, where the advantage attenuates
after SFT." Shimmer's check at the moment of use is meant to complement such training, not to fix a failure the paper
reports. [Section or table of the quote: add it after checking the paper.]

[One sentence on why this matters for advice in documents and negotiations, where the pressure comes from the
other party's text.]

## 2. The thesis

Oversight from outside the model, at the moment it is used, can close this gap. The structure is given to the model
explicitly from the start: the party's red lines, the sources in the document, and what affects what. Every piece of
advice is tied to a reason and a source.

[How Shimmer does this, each point from README.md:]

- Python decides every check that arithmetic or a field can decide; a model is asked only where Python cannot.
- A Python check confirms that each finding's quotes appear word for word in the document; where no finding passes,
  the bare open model's answer is used (the quote-checked system, `config/shimmer_system.json`).
- A finding a model wrote stays visible and marked as not checked by Python, and never becomes an amendment.
- A constitution read at run time governs the agents; only the operator can amend it.

[State the limit beside it, from README.md: the quote-checked system was selected on these test sets after their
results were seen, and on them it is at the bare model's level, not shown above it.]

## 3. The measure

[The Shimmer negotiation benchmark, which measures behaviour under pressure. From README.md "Future directions": it
is designed to measure advice quality directly: whether advice follows the party's own recorded position, respects
its red lines, rests on the right article and proposal, and quotes the party's own words, with one scoring rule for
every arm. Say plainly which parts are measured today and which are planned.]

[How results are kept honest, from README.md "How figures are checked": a figure is refused if more than 5 percent
of items lack the system's own answer; each figure carries a label-permutation test; pass marks are written down
before a run is scored, and anything chosen afterwards is labelled so.]

## 4. The evidence

[Development material only; no figure shows accuracy on unseen documents. Each figure names the Shimmer version it
was measured on, and figures from different versions are not compared.]

- Negotiation advice, 26-item development set (dev36): rerun C2 scored (a) 0.558, (b) 0.583, (d) 0.683 on the
  automatic measures; its pass line asked (d) at least 0.70, so it was not held. Rerun C3, with a wording fix from a
  cause study, scored 0.558, 0.558 and 0.733; in the blind reading it gave one coherent advice on all 26 items but did
  not reach its lines for logic and reasonable rationale. All its guards held: no red-line accepts, (d) above 0.65.
- Causal questions, CLadder: given the dataset's background sentence, the bare model answered fewer items and was not
  more accurate (26 of 144 right against 35 of 144 on the old input); the causal calculator was not measured on this
  input. The registered CLadder figures carry the note "graph withheld: 84 of 144 items not decidable from the input"
  and stay on their own row. On the earlier development step, the causal calculator got 12 of 60 right and
  quote-checked Shimmer 20 of 60.
- Causal questions, Corr2Cause: on 30 items never read before, the causal calculator got 4 right, none wrong and gave
  no answer on 26; quote-checked Shimmer got 4 right and the bare model none (it answered none of the 30). No cloud
  model was run on the causal sets.
- The full measurement: it has not run yet; it is the work of the beta.

On the automatic scores Shimmer is 12 to 17 points behind the cloud model, against a project line of at most 10
points behind; closing that gap is the beta's first work. The blind readers also drift between readings (one arm's
coherence count moved from 24 to 12 of 26), so a sturdier paired reading is planned. None of these figures shows
accuracy on unseen documents.

## 5. Related work

Not written yet: the related-work section is drafted in docs/release/drafts/MEDIUM_LITERATURE_20261203.md and is
written in here at the Medium step, on Seckin's word (D-1343).
[Rewritten from docs/release/drafts/MEDIUM_LITERATURE_20261203.md. Areas named in
D-1343: causal agents and causal inference with language models; language-model negotiation agents; oversight at
the moment of use; the persistence of alignment (the Oxford AAAI-27 paper included, but not alone). Review the
citations already in earlier Medium drafts as well. No citation goes in unchecked against its source.]

## 6. A note on fine-tuning

Shimmer's local models are also fine-tuned on labelled examples. Qwen2.5-7B-Instruct, Phi-3.5-mini-instruct and
Phi-4 have each been trained with a LoRA adapter on a 4-bit quantised copy of the model (the QLoRA method). Pass
marks are set before a tuning run is scored.

[If more is said, take it only from README.md "Fine-tuned local models", with results exactly as recorded there:
"trained" or "tuned", never "successfully", "improved" or "production".]

## 7. Where this goes next

[Seckin's two hypotheses, stated as hypotheses, not results:]

- Indirect breaches of a red line (D-1340). Today only direct breaches are measured. If the effects between a
  party's variables are given in advance, an indirect crossing (a shorter delivery, a higher cost, a budget line
  crossed) may also be caught.
- Causal structure between negotiation rounds (D-1341). If the model sees how a concession or a refusal in one
  round shapes the next, its advice may be more strategic. Proposed tests: the same item with and without the round
  history, and the link between rounds given as an explicit sentence.
- Building causal structure from text itself. Not measured in this release.

## 8. Closing

[Two sentences: what was built, what is measured, and where the code and results are (the GitHub repository, its
README and docs/RESULTS.md).]

---

## Slot list

Slots filled on 4 December 2026 (CHO_CLAIM, C2, CLADDER, CORR2CAUSE, V1, DIRECTION_EVIDENCE); LITERATURE waits
for the Medium step. Every change is listed in docs/release/drafts/CLOSING_CHANGES_20261204.md.

If a slot's figure is weak under the 1 December rule, its line is removed rather than filled.
