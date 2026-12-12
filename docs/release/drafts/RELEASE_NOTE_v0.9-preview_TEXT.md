# Shimmer research preview (v0.9-preview) release note (draft text, not published)

Status: draft for the operator, filled on 4 December 2026. Nothing here is published or pushed. This file replaces RELEASE_NOTE_v1.0-beta_TEXT.md for the release now named the research preview (D-1374); the older file stays as record. All dev36 and causal figures are development figures, never confirmatory and never release code claims. Newest result first.

---

## Shimmer research preview

Release date: 3 December 2026. Package version 0.9.0, tag v0.9-preview, created at the public export commit on 4 December 2026. The code was frozen and gated at commit 935d6673a62369771a1ba5000c6caecbb8af5d3f, internally tagged v1.0-beta (1.0.0b1); that tag stays private as record. Gate status at that commit (final gate for #333, rented A10, D-1306): 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348), nothing unexpected and nothing missing, 63 billed minutes, 1.35 USD, termination confirmed.

### What this is

Shimmer reviews documents against rules that a person writes down, and advises on drafts across the rounds of a negotiation. It runs on open-weight models, on a rented GPU or your own machine. Code decides whatever it can compute; what a model wrote is shown and marked as not checked. Proposed changes come back as a Word file with tracked changes, for a person to accept or reject. Privacy outranks every other rule.

The research preview follows v1.0-alpha (22 November 2026) and comes before the beta. The preview is a freeze of the code; the beta measures the finished system on every test, and 1.0 follows.

### What is in this release

Which Shimmer
- Plain Shimmer (frozen at commit e9cccd28): the review pipeline alone, kept as a baseline for reproducing earlier figures.
- Quote-checked Shimmer (from 2 December 2026): the pipeline, a Python check that each finding's quotes appear word for word in the document, and the bare model's answer where no finding passes that check; one setting chooses it (`system` in `config/shimmer_system.json`).
- New Shimmer: quote-checked Shimmer with the negotiation advisor's fixes (each party's own position block per proposal, red lines as a hard rule, a check that reasoning and quotes rest on the right party, article and proposal), built and switched off until measured.
- Coherent advice (NEG-COHERENT-A, check 845): a strategy line, a reason-first block and a links block for the negotiation advisor, all off as shipped; its development runs C1 (`8b0e1adb`), C2 (`ce57a0e1`) and C3 carry their own commits as their version (D-1243), not the release commit. None of them met its pass line (see Measured results).
- Assembled advice (NEG-ADVICE-ASSEMBLE-A, check 846): one document per item built by Python from a saved advice answer, every part marked by who supplied it, with a Word view.

Review desk and install
- A Turkish guide and a Turkish desk beside the English ones (#337, closed).
- The review desk on a laptop without the local model (#334) and six small desk faults fixed (#338).
- Keyless local mode, the desktop starter's default since the alpha, for local trial only (loopback); credentials and the desk access key stay in 1.0 (#340).

Negotiation
- Red lines the operator gives (the party's mandate), used together with red lines read out of the document text, with items that test them (#278, #335).
- A counterfactual step in the negotiation game: other tables and the acceptance rule in the prompt (#312).
- Flagging legally significant changes between source and proposed text (#309).
- A check that the scorer reads a known sample correctly, and a warning when too many answers go unread (#326, closed); earlier synthetic negotiation figures re-scored after deduplication (#324, closed).

Table claims and reasoning
- An operator rule can declare a table or passage comparison when one needs it (#323).
- Stepwise reasoning steps that ran to their output cap are no longer labelled as crashed (#322).
- The scorer reads SciTab development-detection bases as answered or unanswered correctly (#325, closed).

Measurement and sets
- This group lists the design and set work in the tagged code; the new sets are not yet measured (D-1243: work already measured is not measured again).
- Targets and tests written before results, and the new set design (#329; docs/loop/stages/BETA_PREREG.md).
- New validation, pilot and test sets for the next measurements (#319). No synthetic item enters a final test, and there is no negotiation final test in the preview.
- Test sets are now produced with an open model on a rented machine (#320).

Tools for rented machines (review output is unchanged)
- Fixes to the tools that start and clean up rented machines (#327, #339, #328, #343), and a rented full-gate kind (`suite_launch` kind gate).

Process
- Two code freezes with a full check (#332).
- Final gate, version, tag and release text (#333). The clean install from the README alone moves to the beta with #211 and #155.
- Rules added on 3 December 2026 (docs/loop/RULES_20261201.md): rule 30 (a reasonable rationale is read by two independent blind readers), rule 31 (a justified abstention counts beside the score; the beta, not built in this release), rule 32 (a smoke gate before every paid run; `tools/loop/smoke_gate.py`, merged after the code freeze, so not in the tagged tree).

### Measured results

Every figure names its Shimmer version, and no figure is compared across versions. All on development material.

- Negotiation advice, dev36 set (26 items, P26 automatic scores (a), (b), (d)). Newest first.
  - Rerun C3 (cause-study wording fix): 0.558, 0.558, 0.733. Blind reading, three Opus readers, majority, yes of 26 (coherent, logical, right source, reasonable rationale): 26, 4, 11, 4. Its lines (logical at least 9, reasonable rationale at least 6) were not met; all its guards held (no red-line accepts, (d) above 0.65).
  - Rerun C2 (`ce57a0e1`): 0.558, 0.583, 0.683. Its pass line asked (d) at least 0.70; it got 0.683 and is reported as is, not held. Re-read: 23, 5, 9, 4.
  - C1 (`8b0e1adb`): 0.575, 0.575, 0.717, (g) no advice 0.177; development bar not met.
  - Before the fix (`814ce7f8`) in the latest reading: 12, 10, 19, 6. From the reading before it: cloud model 24, 22, 15, 12; bare model 23, 6, 6, 4.
  - Reader drift is large (the before-fix arm's coherence moved from 24 to 12 between two readings), so a sturdier paired reading is planned for the beta. On the automatic scores Shimmer is 12 to 17 points behind the cloud model; the project's line is at most 10 points behind, and closing this gap is the beta's first work.
- Causal reasoning (the causal calculator E and quote-checked Shimmer QS). Development steps, not registered results.
  - Fix2, 30 Corr2Cause items never read before: E 4 right, 0 wrong, 26 no answer; QS 4 right; bare model 0 (no answer on all 30).
  - CLadder with the dataset's background sentence (bare model only; the calculator's smoke check failed): 26 of 144 right (0.181) against 35 of 144 (0.243) on the old input; it answered fewer items (no answer 89 to 106, exact paired p 0.016) and was not more accurate (p 0.20).
  - Fix1: CLadder E 12 of 60 right, QS 20; Corr2Cause E 12 of 60, QS 13.
  - The constrained-decoding step (D-1325): no separate result recorded in this release.
  - The registered CLadder figures carry "graph withheld: 84 of 144 items not decidable from the input" and stay on their own row. No cloud model was run on the causal sets.
- ContraDoc n41 (14 documents): the official figures 6, 6 and 8 (Shimmer, bare model, cloud model) stand. A look at the records without running any model points to the likely cause of Shimmer trailing on 2 documents: the hand-written sentence splitter left two sentences joined at a missing space, so the conflicting statements were never compared. A ready-made splitter (pySBD 0.3.4) did worse on these texts (it merged 231 of our splits; 19 of 20 documents regressed). A two-pattern fix is built but not yet measured; it is a beta item.
- Negotiation pilot kappa, negotiation validation, SciTab larger set: not measured in this release.

Figures on material seen during development do not show accuracy on unseen documents.

### Known limits

The preview is a freeze of the code; the beta measures the finished system on every test. See docs/LIMITATIONS.md. Negotiation is validated on synthetic and public items only, on small sets.

### Not in this release

- The full-set final test and the negotiation final test: the beta (#259).
- Larger negotiation sets: the beta.
- Clean install from the README alone (#211, #155): the beta.
- A justified-abstention bonus beside each benchmark's own score (D-1310): the beta, pre-registered before any of its runs.
- Re-measuring the cloud and bare models on the same items as Shimmer: the beta (#292).
- The sentence-splitter fix for ContraDoc and a sturdier paired blind reading: the beta.
- Path-count link suggestion on the knowledge graph: planned for 1.0 (#308); its milestone on GitHub was not rechecked for this note.
- Review desk access key, credentials and security: 1.0 (#340). Personal data checks, masking and sensitive mode: 1.0 (#313).
- The live negotiation simulation session: the first task of the beta, run on the preview version.

### Spend

Rented machines: about 748 USD of the 765 USD ceiling.

### Licence and citation

As in the README. MIT licence; cite with CITATION.cff, version 0.9.0.
