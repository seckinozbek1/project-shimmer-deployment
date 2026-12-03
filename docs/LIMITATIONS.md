# Shimmer limitations

What Shimmer does not do, and the limits on what its results show. This text was moved
from the README on 19 November 2026 (D-816); the short [README](../README.md) links here.
What it does is in [METHOD.md](METHOD.md), and every result with its conditions is in
[RESULTS.md](RESULTS.md).

## Limitations

- Version 1.0 is not yet released (see [the first results](RESULTS.md#first-results-november-2026)). The current code is a development state, close to a pre-alpha: expect gaps and changes.
- The cloud model and the bare model were each measured once, on a limited set of items. On the ContraDoc and SciTab steering subsets (40 documents and 78 claims), Shimmer and the two references were scored on the same items, but in different runs and on different dates (the references on 13 November 2026, Shimmer in runs of 18 November 2026 on code from before that night's fixes). Under the project's own rules that Shimmer run (quick subset 0127b080) does not count: it is void on integrity, with many items undecided, and it is below both bars. On the negotiation pilot, the bare-model figure comes from older saved answers without the Python step, and the cloud-model figure covers 14 of the 18 items. Elsewhere Shimmer and the two references were not measured on the same items. Re-measuring both on the same items is planned after version 1.1.
- It is a prototype. Coverage depends on the corpus: Python can check only rules
  whose fields and scope the document and the conventions make usable.
- Model output can be incomplete, wrongly cited or self-contradictory. Read the
  marked model findings as unchecked.
- A finished process or a downloadable ZIP does not prove complete coverage.
  Check missing evidence, capped replies, failed contracts and unjudged rules
  before you accept a result.
- Accuracy on unseen documents rests on few items. On 21 November 2026 the system was
  scored on untouched items (items not used to build or tune it): ContraDoc 0.875
  on 8 documents, with a chance test p of 0.249, so luck alone could give it; SciTab
  0.846 on the 13 of 15 claims it answered (0.733 if the 2 unanswered count as wrong),
  read again from the same answers after a reader fault was fixed, with the coverage
  rule loosened by the project owner after the result was seen; on 31 synthetic
  negotiation items, conflict 0.955, open point 0.393 and advice matches the next round 0.299
  (whether the stance the system advised for an article, accept, change or reject, matches what
  actually happened to that article in the next round). On the 20 of those items the cloud model
  also answered, the system's open point 0.407 and advice matches the next round 0.330 are about equal to the cloud model's 0.381 and 0.295.
  See [RESULTS.md](RESULTS.md#first-results-on-untouched-items-21-november-2026). The final test set
  has not been run.
- "Domain-agnostic" holds only in a narrow sense: no domain vocabulary is written
  in the code (it is declared in `config/domain_vocabulary.json`), and the
  pipeline has run on development material from several fields. The results
  differ widely from one field to another.
- Shimmer's cloud backend (provider models) has no figure on the results page; the
  cloud model figures there are references only. Every measured Shimmer run so far
  used open-weight models on a rented GPU.
- The FACT_CHECKER agent is withheld from every run that uses the shipped
  `config/review_scope.json` (`withheld_audit_agents`), because on an earlier test
  every item it returned in three runs was wrong. It stays registered, so the checks between model
  families are unchanged.
- The ontology has no learned update method. Two attempts with a graph neural
  network were tried and failed their bars, which were written before any figure
  (D-820). First, a network trained on a declared training set showed no gain over
  the reference on any of 5 seeds (GNN_TRAIN_R2, 19 November 2026). Second, a
  relation-aware redesign lost to a logistic regression over path counts on all 40
  development graphs for link prediction: mean reciprocal rank 0.34 to 0.42,
  against 0.73 to 0.75 (lane gnn-redesign, 20 November 2026). The likely cause is
  that the network scores each node separately, while the pattern it had to find
  lies between two nodes. Versions 1.0 and 1.05 use the knowledge graph without a
  network. A model that looks at node pairs, and any further network attempt, is
  planned for version 1.1.

## What it does not do

- Mask sensitive content in flight. See [Privacy](THREAT_MODEL.md#privacy-law-iv).
- Serve more than one operator. See [Access](THREAT_MODEL.md#access-one-operator).
- Offer a proven local Draft. Draft mode writes a memo with the drafter model of
  the chosen backend (a provider model under Cloud, a local model under Local, with no
  provider call), then reviews it; local Draft is not yet proven end to end.
- Resume a stopped run from the middle.
- Feed what it stores across runs (the ontology) back into a review. The one
  exception is the operator's own stored answers to external-rule conflicts, read
  only when `input/external_rules/` exists.
- Use a knowledge graph in a review by default. One switch, `config/ontology_runtime.json`,
  off as shipped, lets a graph of the document under review (built during the run from its
  headings and declared cross-references, never from the stored ontology) suggest some of the
  passage pairs checked for contradictions, for a measurement only. The operator's amendment
  INFRA-058 allows that mode; the graph has not been measured in a review, and the beta makes
  no paid run of it (D-1170). See Future directions below.
- Show accuracy on a final test set. The untouched-item figures of 21 November 2026
  are few, the ContraDoc figure is within what luck alone could give, and the SciTab
  coverage rule was loosened after the result was seen ([RESULTS.md](RESULTS.md#first-results-on-untouched-items-21-november-2026)).

## Future directions

- Knowledge graph. Beta finding (2 December 2026, D-1170): the per-document graph, built
  from headings, adds new passage pairs on few ContraDoc documents. On the 60 untouched
  ContraDoc documents, 44 have a single section, where the graph can propose nothing; 12
  documents get pairs the ranker had not picked. This is a count with a word ranker and no
  model, not a measured accuracy. The graph code stays off by default.
- Version 1.0 plan: a graph of entities and events that grows as documents arrive (a
  streaming "office" demonstration), with entity merging before pairing (as in arXiv
  2510.14271), pairs ranked first when they share an entity with a differing attribute
  (number, date, place, actor; ContraDoc's main contradiction type), and a graph
  neighbourhood of linked passages judged in one call (as in ContraVis, arXiv 2609.27014,
  and GraphCheck, arXiv 2502.16514). It will be measured with the graph on and off.
- Negotiation measure (D-1251, issue #351). Two reviews of attempt 3's development answers
  found faults the current measures do not see. New measures, computed in Python: a
  symmetric M1 (one not_stated rule for every arm), advice that follows the party's own
  recorded position, red-line violations, reasoning that rests on the right party, article
  and proposal, quotes from the party's own position, label and stance consistency, and the
  share of proposals with no advice. On attempts 3 and 4 they are side measures added
  afterwards; they are the primary measures for the new Shimmer's development re-run and the
  1.0 test set. M4 and M10 measure prediction of what happened next, not advice quality.

## Privacy, in one line

While the masking layer ships switched off, Shimmer protects private content by
refusing a sensitive run, not by masking it; the full statement is in
[THREAT_MODEL.md](THREAT_MODEL.md#privacy-law-iv).
- Synthetic negotiation items were to be written by OLMo-2-1124-7B-Instruct (Apache 2.0). That model is also subject to the Gemma Terms of Use and its Prohibited Use Policy, because it was tuned on outputs of other models (D-1000). The OLMo route ended without a usable item: its one pre-registered 6-item trial assembled 0 of 6 items (D-1009), and no OLMo-generated item is in use. The generator in use is a Claude model through the API, claude-sonnet-4-6: the 40 December negotiation items were written by it from seeded cards, checked in Python, and labelled blind by two Claude models (claude-opus-4-8 and claude-haiku-4-5), and a Claude model is also the cloud reference those items were scored against. Generator, labellers and cloud reference share one model family, so agreement may be inflated by shared habits ([RESULTS.md](RESULTS.md#final-negotiation-measurement-of-the-beta-3-december-2026)). Every generated item is labelled synthetic and model-generated, with the model named. Use is for research and evaluation.
