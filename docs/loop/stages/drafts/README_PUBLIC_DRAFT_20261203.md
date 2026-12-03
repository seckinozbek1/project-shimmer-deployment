# Project Shimmer

Shimmer reviews documents against rules that a person writes down, and advises on
drafts across the rounds of a negotiation. It runs on open-weight models, on a rented
GPU or your own machine. Every figure it can check, it checks in plain code. Proposed
changes come back as a Word file with tracked changes, each one cited, for a person to
accept or reject. It never edits a source document, and every step leaves a record
that a reader can inspect.

How a review runs and how the agents are governed: [docs/METHOD.md](docs/METHOD.md).

## What Shimmer offers

- **Open-weight models; review needs no model provider.** Every measured Shimmer run so far
  used open-weight models on a rented GPU. The local profile means no call to a model provider
  and no web access from inside the run, wherever the run takes place. Only drafting
  under the cloud profile calls a provider model.
- **A traceable record.** Every model call (embedding calls aside) saves its reply,
  the payload sent and the decoding settings; when redaction is on, only hashes and
  lengths of the texts are kept. The layers read from each document (tracked insertions and
  deletions with their authors, comments, footnotes) are listed, and anything that
  could not be read is recorded, never skipped.
- **Changes verified in Python.** Sums, bands, missing fields and changes from an
  earlier version are computed in code. A proposed change is written only from a
  finding that code computed. A finding a model wrote stays visible, marked as not
  checked by code, and never becomes a proposed change.
- **Word output with tracked changes.** Alongside a JSON review record and Markdown
  summaries, a review produces a Word file with real tracked changes. The review
  findings summary and the negotiation draft can also be written in Turkish
  (`--output-language tr`).
- **Several agents that check each other.** The agents run on models from different
  families, under a constitution read at run time that only the operator can amend.
- **Measurement discipline.** Pass marks are written down before a figure is read,
  each test set is scored once (one recorded exception, listed in the results), a coverage rule refuses a figure when more than 5
  percent of answers are missing, and a chance test is reported where one applies.
  The rules and where they come from: [docs/LESSONS.md](docs/LESSONS.md).
- **Built for negotiation.** Shimmer reads each party's recorded positions, works out
  which proposals clash with them, and gives advice on each proposal: accept, change
  or reject. The operator can add red lines of their own. It is measured on a
  benchmark of its own, built for drafts that go through several rounds (see
  [The negotiation benchmark](#the-negotiation-benchmark)).

## Which Shimmer

Every result names the version it was taken with:

- **Plain Shimmer** (frozen at commit e9cccd28): the review pipeline alone, kept as a
  baseline for reproducing earlier figures. Figures taken before that freeze name
  their own code.
- **Quote-checked Shimmer** (from 2 December 2026, defined at commit 206c8891): the
  pipeline, a Python check that each finding's quotes appear word for word in the
  document, and the bare model's answer where no finding passes that check. The bare
  model is an open model asked directly, with nothing around it: Phi-4 on document
  review, and Qwen2.5-7B-Instruct, the open model Shimmer's negotiation advice builds
  on, on negotiation. One setting selects this version (`system` in
  `config/shimmer_system.json`). For now the two parts are combined after both have
  run, so a single review from the launcher or the review desk gives the pipeline part
  only. The operator has approved the amendment for combining inside a run (INFRA-059);
  that step is built and ships switched off. This version was chosen on test sets whose
  results had already been seen, where it scores level with the bare model. It will be
  confirmed on items not used yet.
- **New Shimmer** (its first development run uses commit 814ce7f8): the pipeline as it
  stood for the third negotiation development attempt (commit 02269d72) with the
  negotiation advisor's fixes (a block stating each party's own position for each
  proposal, red lines as a hard rule, a check that reasoning and quotes rest on the
  right party, article and proposal). The fixes are built and ship switched off until
  measured.

Figures are never compared across versions. Version 1.0 will measure the finished
system again on every test, in one pass.

## First results

On 21 November 2026 Shimmer was scored for the first time on untouched items: items
the project had not used to build or tune it. The pass marks were written down before
any score was read, and each set was scored once. The one exception is SciTab: after
a fault in the code that reads the answers was fixed, it was read a second time on the
same outputs.

| Task | Untouched items | Result | Conditions | Version |
|---|---|---|---|---|
| Contradictions in documents (ContraDoc) | 8 documents | accuracy 0.875 (range 0.625 to 1.0), 7 of 8 right, no false alarms | chance test p 0.249; answering "no contradiction" every time scores 0.75 on this set | plain Shimmer, alpha (commit f1d58f93) |
| Claims about scientific tables (SciTab) | 15 claims, 4 tables | accuracy 0.846 on the 13 answered (range 0.769 to 1.0), chance test p 0.026 | read a second time on the same outputs after a reader fault was fixed; 0.733 if the 2 unanswered count as wrong; the coverage rule was loosened for this set by the project owner after the result was seen | plain Shimmer, alpha (commit f1d58f93) |
| Negotiation, conflict with the advised party's position | 31 synthetic items, 197 proposals | conflict detection 0.955 (range 0.924 to 0.980, chance test p 0.0001) | synthetic items written by a program | plain Shimmer, alpha (commit f1d58f93) |
| Negotiation, code checks on the advice | same | 1.0, with 2.5 percent of advice entries dropped | the pass mark allows at most 10 percent dropped | plain Shimmer, alpha (commit f1d58f93) |
| Negotiation, coverage | same | 192 of 197 proposals answered | the bare model left 120 of 197 without an answer | plain Shimmer, alpha (commit f1d58f93) |

Range: the 95 percent interval, from a bootstrap that draws the items again many
times and recomputes the score each time.

**Development figures.** Version: plain Shimmer, code of 18 and 19 November, before
the e9cccd28 freeze. These were taken on material seen while the system was being
built. On 15 ContraDoc documents, contradiction F1 was 0.615 (precision 0.667, recall
0.571). Counting only items the model actually decided, accuracy is 0.267 (overall
0.667, 9 of 15 by silence). On 47
SciTab claims, macro F1 was 0.776 on the two classes the set holds and 0.517 on the
declared three classes. On an 18-item negotiation pilot (179 proposals), within plain
Shimmer, the conflict measure rose from 0.419 to 0.629, a paired gain of 0.210
(range 0.103 to 0.322), and dropped answers fell from 11.2 percent to 0; the
conflict class itself scored F1 0 (none of the 12 conflicts found).

Sources, dates, versions and conditions for every figure, with the references and the
earlier runs: [docs/RESULTS.md](docs/RESULTS.md).

## The negotiation benchmark

Shimmer has its own benchmark for drafts that go through several rounds. It measures
one thing: given the history of a negotiation, can a system predict what happens to
each proposal in the next round? Each item is built from a seeded card, checked in
Python, and labelled blind, by labellers who do not see how it was generated.
Two untouched sets have been scored: 31 synthetic items with 197 proposals in
November, written by a program, and 40 synthetic items in the final measurement of the
beta in December, written by a Claude model (claude-sonnet-4-6) and labelled by two
other Claude models (claude-opus-4-8 and claude-haiku-4-5).
The measures:

- **Conflict** (M1): does a proposal clash with the position of the party being
  advised? Scored with macro F1, which weighs each answer class equally.
- **Open point** (M10): is a proposal still open to change, or already settled?
- **Advice matches the next round** (M4): does the advised stance match what happened
  to the proposal next (accept when it was kept, change when it was changed, reject
  when it was removed)?
- **Budgeted accuracy**: correct answers over all entries, where a blank or malformed
  answer counts as wrong and a system may set aside at most 5 percent as not sure.

**Beside a large cloud model.** Shimmer, running a 7B open-weight main model and a
small checking model, was
compared with a cloud model (claude-opus-4-8) on the 20 synthetic items the cloud
model was scored on. Version: plain Shimmer, alpha (commit f1d58f93); the cloud model
is a reference, not Shimmer.

| Measure (20 items, 132 proposals) | Shimmer | Cloud model |
|---|---|---|
| Open point: is a proposal still open to change? | 0.407 (range 0.348 to 0.480) | 0.381 (range 0.334 to 0.449) |
| Advice matches the next round | 0.330 (range 0.244 to 0.435) | 0.295 (range 0.221 to 0.364) |

The ranges overlap, so there is no measurable difference between the two. On all 31
items, with the same version, Shimmer scores 0.393 on "open point" and 0.299 on "advice
matches the next round".

**The final negotiation measurement of the beta.** On 3 December 2026 four arms were
scored on 40 synthetic items not used before: the bare model (Qwen2.5-7B-Instruct,
asked directly), quote-checked Shimmer, quote-checked Shimmer with retrieval (a short
record of the relevant passages, built in Python for each proposal), and a cloud model
as a reference, reading the bare model's prompts word for word. Every arm had the same
instructions and the same "not sure" option, and every arm answered within the 5
percent coverage rule. Version: quote-checked Shimmer (before the fix), commit
87541262. Quote-checked Shimmer was chosen as the default on public test sets whose
results had already been seen; this is its first use on negotiation. The cloud
reference is a Claude model, of the same family as the model that wrote the items and
the models that labelled them, so its agreement with the labels may be inflated.

| Measure (40 items) | Bare model | Quote-checked Shimmer | Quote-checked Shimmer with retrieval | Cloud model (reference) |
|---|---|---|---|---|
| Conflict (M1) | 0.480 | 0.643 | 0.667 | 0.923 |
| Advice matches the next round (M4) | 0.404 | 0.462 | 0.481 | 0.532 |
| Open point (M10) | 0.332 | 0.322 | 0.314 | 0.518 |

Against the bare model it is built on, quote-checked Shimmer scores higher on conflict,
by 0.163 (range 0.101 to 0.224), and on "advice matches the next round", by 0.058
(range 0.007 to 0.124). With retrieval the gains are 0.186 (range 0.125 to 0.265) and
0.077 (range 0.019 to 0.125). On open point it is level with the bare model: 0.010
lower (range 0.036 lower to 0.002 higher), and 0.019 lower with retrieval (range 0.054
lower to 0.001 higher).

Part of each quote-checked answer is the bare model's, taken where no finding passed
the quote check. Quote-checked Shimmer took the bare model's answer for 0.157 of 254
entries on conflict, 0.135 of 156 on "advice matches the next round" and 0.134 of 253
on open point; with retrieval, 0.224, 0.096 and 0.118.

The conflict figures need one more caveat. The scorer applies a Python step that marks
a proposal "not stated" to the two Shimmer arms only, not to the bare model or the
cloud reference. A symmetric side measure (information only, no verdict), written down
before these results were read and read afterwards, applies the same step to every arm:
there quote-checked Shimmer leads the bare model on conflict by only 0.017 (range 0.021
lower to 0.055 higher). So most of the conflict gap comes from the scoring step, not
from the advice. Another side measure, information only: red-line violations were 8 of
36 items for the bare model, 4 for quote-checked Shimmer and 2 with retrieval. The gain
on "advice matches the next round" does not depend on this step.

The pass marks, written down before the run, set two conditions for each measure. For
quote-checked Shimmer, one condition holds and the other does not on all three
measures, so each reading is an indicator only, not a claim; the retrieval arm is
reported as an indicator only by design. The cloud reference stays ahead on conflict and open
point. The items are synthetic and the set is small. The project's own code check at
commit 87541262 had 15 failing checks: the 11 known failures and 4 more (checks 292,
339, 395 and 530), listed in the results record beside the figures
([docs/RESULTS.md](docs/RESULTS.md#final-negotiation-measurement-of-the-beta-3-december-2026)).
Version 1.0 will measure these again with the finished Shimmer.

## Roadmap and current limits

The final test set is still to be run, and the first results rest on small sets. The
two measures "open point" and "advice matches the next round" score a prediction of
what the parties did next, not the quality of the advice, and are not yet
distinguishable from chance (p 0.753 and p 0.938 on the 31 items; plain Shimmer,
alpha, commit f1d58f93). Operator red lines have so far been tried only with sample red
lines the project wrote, on development items. The work not yet measured will run
next, with the new Shimmer. Masking of sensitive content is built but off, so for now
a run marked sensitive is refused. Each installation serves a single operator for now, and
local drafting without a provider is not yet proven end to end. Some parts are built
but switched off (the institution finder, the fact-checker, the graph network), each
with its reason. The full list: [docs/LIMITATIONS.md](docs/LIMITATIONS.md) and
[docs/THREAT_MODEL.md](docs/THREAT_MODEL.md).

## Future directions

The negotiation scorer will also score the reasoning behind each piece of advice
(whether it rests on the advised party's own recorded position and red lines, and on
the right article and proposal), not only the label, with the same scoring rule for
every model compared.

Negotiation advice can already be turned into a Word draft with tracked changes, with the
reasoning and quotes as margin comments; it is built from saved answers, not inside a
run, and sample outputs will be published with the new Shimmer. The knowledge graph
stays off by default; a graph of entities and events that grows as documents arrive
is planned for version 1.0, measured with the graph on and off.

## How to start

- Install, hardware and cost: [docs/INSTALL.md](docs/INSTALL.md)
- First review, step by step: [English](docs/GUIDE_EN.md), [Turkish](docs/GUIDE_TR.md); every task: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- The review desk, one plain page for a single review: [docs/DESK_GUIDE.md](docs/DESK_GUIDE.md), in Turkish [docs/DESK_GUIDE_TR.md](docs/DESK_GUIDE_TR.md).
  English by default, Turkish selectable on the page.
- Keyless local mode, the desktop starter's default, is for local trial only: any
  program or user on this computer can reach every protected route. Other computers
  are refused, and a non-local address needs the token.
- Agents, output files, server routes and settings: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md)
- Results and testing rules: [docs/RESULTS.md](docs/RESULTS.md), [docs/LESSONS.md](docs/LESSONS.md)
- Contributing: [CLAUDE.md](CLAUDE.md) and the founding design, [genesis.md](genesis.md)

## Citation and licence

Cite with [CITATION.cff](CITATION.cff). MIT licence ([LICENSE](LICENSE)). Version:
[VERSION](VERSION); changes: [CHANGELOG.md](CHANGELOG.md).
