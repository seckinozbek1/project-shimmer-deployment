# Project Shimmer

Shimmer reviews documents against rules that a person writes down. It reads the
documents, compares their figures and fields with those rules and with reference
material, and proposes cited amendments for a person to accept or reject. It never
edits a source document, and every step leaves a record a reader can inspect.
It also advises on multi-round negotiation drafts, and can save that advice as a Word
draft with tracked changes and margin comments (`scripts/neg_advice_docx.py`).

- Several agents built on models from different families check each other.
- Python decides every check that arithmetic or a field can decide; a model is
  asked only where Python cannot.
- A constitution read at run time governs the agents; only the operator can amend it.
- A finding a model wrote stays visible and marked as not checked by Python. It
  never becomes an amendment.
- The negotiation advisor's coherent variant (a strategy line, linked reasons, assembled into one document per item by Python) is built and off as shipped; its development figures name the commit they were run at.
- No knowledge graph feeds a review as shipped; one switch, off by default, lets a
  graph of the document under review suggest passage pairs, for a measurement only
  ([docs/LIMITATIONS.md](docs/LIMITATIONS.md)).

**What "Shimmer" means from 2 December 2026.** Shimmer is the quote-checked system: the review pipeline, a
Python check that each finding's quotes appear word for word in the document, and the bare open model's
answer where no finding passes that check. One setting chooses it (`system` in `config/shimmer_system.json`).
The choice was selected on these test sets, after their results were seen; confirmation must come from items
not used yet. On those sets it is close to the bare model and not shown above it, except on SciTab, where it is slightly above;
part of its answers are the bare model's. For now the two parts run side by side and are combined after both ran: a single review run
from the launcher or the desk is the pipeline part only. Plain Shimmer, the pipeline alone, is kept only as a
frozen baseline for reproducing earlier figures. Details: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md).

**Status: research preview, version 0.9.0 (3 December 2026), tag `v0.9-preview`.** It is a freeze of the code, not a
release that met its targets. The beta comes next and runs the final tests; 1.0 follows. The earlier freeze
v1.0-alpha (22 November 2026, named under an older scheme) is kept as the tag `v1.0-alpha-freeze-f`. The full code
check ran on commit `935d6673` (636 checks: 619 passed, 6 skipped, the 11 known failures); the public snapshot was
exported later and differs from it in 105 files, 10 of them code, configuration or version files.

## First results

No figure here is a final result: the final tests have not been run. Each figure names its Shimmer version, and
figures from different versions are never combined or compared. The bare model is the open model Shimmer builds on,
asked directly; the cloud model is a large Claude model. Both are references, not Shimmer. Sources and conditions:
[docs/RESULTS.md](docs/RESULTS.md).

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

- **40 negotiation items.** Claude models wrote and labelled them, and the cloud model is Claude too, so its lead may
  be inflated. Shimmer minus the bare model (95 percent range): M1 +0.163 (0.101 to 0.224), M4 +0.058 (0.007 to
  0.124), M10 -0.010 (-0.036 to 0.002). Most of the M1 gain comes from a scoring step applied to Shimmer only; with
  it on every arm the gain is +0.017 (-0.021 to 0.055). M4 and M10 measure prediction of the next round, not advice
  quality. On 13 to 16 percent of rows Shimmer's answer is the bare model's. The pre-registered reading is "indicator
  only", and the code check at that commit failed 4 checks beyond the known 11.
- **14 ContraDoc documents.** No difference was shown between any two arms. Always giving the most common answer
  would score 13 of 14, above every arm. "New Shimmer" here carries the ContraDoc fixes of 3 December.
- **21 November.** ContraDoc is not distinguishable from chance (p 0.249); answering "no contradiction" every time
  scores 0.75 on this set. SciTab: 11 of the 13 answered claims were right (0.846), read a second time after a fault
  in the code that reads answers was fixed; the coverage rule was then loosened for this set, after the result was
  seen. The bare model left 120 of 197 negotiation proposals unanswered, so it got no figure under the rule then in
  force. Open point and stance cannot be told from chance.
- **How Shimmer was chosen.** The quote-checked system was selected on three sets after their results were seen, so
  they do not confirm it. On ContraDoc (60 documents) it equals the bare model. On SEM-TAB (409 statements) it is
  close to the bare model, not shown above it (+1.02 points, range -0.55 to 2.60). On SciTab (118 claims) it is
  slightly above (two-class macro-F1 0.763 against 0.743, +1.99 points, range 0.09 to 5.28).

### Development results

Each fix was chosen after earlier results were seen; some steps ran on new items, but none is confirmatory. Details:
[docs/RESULTS.md](docs/RESULTS.md#development-results-december-2026).

**Negotiation advice (dev36, 26 items).** These runs switch on advisor features that are off as shipped: a position
block per proposal, red lines as a hard rule and, in C1 to C3, one strategy line with linked reasons.

| Arm | Conflict (scored alike for every arm) | Follows own position | Cites own position | Its pass line |
|---|---|---|---|---|
| Before the coherence fixes, `814ce7f8` | 0.617 | 0.625 | 0.392 | none set |
| C1, `8b0e1adb` | 0.575 | 0.575 | 0.717 | not met |
| C2, `ce57a0e1` | 0.558 | 0.583 | 0.683 | not met (5 of 8 lines failed) |
| C3, `12166d2b` | 0.558 | 0.558 | 0.733 | not met (logic, reasonable rationale) |
| Bare model | 0.350 | 0.500 | 0.283 | reference |
| Cloud model | 0.783 | 0.792 | 0.833 | reference |

"Cites own position" is the share of proposals where the party holds a position and the advice cites it. C2 and C3,
the latest versions, are 10 to 23 points behind the cloud model. The project's target is to be no more than 10 points
behind; only C3's "cites own position" meets it.

Blind readers judged each answer on five criteria: (a) one coherent piece of advice, (b) logical, (c) strategic, (d)
right source, (e) reasonable rationale. The single-answer readings of 3 December drifted by up to 24 of 26 between
readings of the same answers. A paired reading on 10 December showed every pair of answers side by side. It is a
development row beside the old readings, relative only, and cannot turn a missed pass line into a pass. The arms ran
under different prompts. Its readers are Claude Opus, the same family as the cloud model, and may favour it.

| Paired reading: score against the other five arms (0.5 = even) | Cloud | C3 | C1 | C2 | Before the fixes | Bare |
|---|---|---|---|---|---|---|
| (a) one coherent piece of advice | 0.82 | 0.65 | 0.62 | 0.43 | 0.27 | 0.22 |
| (e) reasonable rationale | 0.92 | 0.48 | 0.48 | 0.34 | 0.43 | 0.35 |

**Causal questions.** The causal calculator (a model writes out the causal fields, Python computes the answer, and
it declines when it cannot) got 4 of 30 new Corr2Cause items right, none wrong, 26 declined; the bare model got
none. A rationale wording fix was a step back on CLadder (3 right against 7, same 20 items). No cloud model ran on
the causal sets. CLadder with its background sentence is reported on its own and never beside the registered CLadder
result, where the graph is withheld.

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
and the Phi-4 adapter's pre-registration. The results, as recorded:

- Producer: a later training attempt on checkpoint 168's recipe did not meet one of its pass marks as written
  ([docs/loop/LESSONS.md](docs/loop/LESSONS.md), L-12).
- Auditor: checkpoint 896 is pinned with its quality gates recorded as not passed (`config/final_models.json`).
- Phi-4 judge: of two checkpoints in its second attempt, one passed its pass marks in an in-sample reading; it
  stayed below the bare model with reasoning on SciTab (LESSONS, L-11).
- Phi-4 adapter of 1 December 2026, development data: outside Shimmer, 0.8583 accuracy on 247 SEM-TAB table
  statements, where plain Shimmer, the earlier system, scored 0.7895
  ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Loaded inside quote-checked
  Shimmer, on 218 statements, its reading was ruled not valid by its own rule (43 of 47 tables completed, and the
  reply records did not carry the adapter's identity); that reading showed no gain from the adapter (0.8578 with
  it, 0.8624 without). A valid reading inside Shimmer is not measured in this release, and the judge ships
  without the adapter.

No adapter result here is a claim about unseen documents.

## Where to start

- What Shimmer does, how a review runs, the constitution and agents: [docs/METHOD.md](docs/METHOD.md)
- Install, hardware and cost: [docs/INSTALL.md](docs/INSTALL.md)
- First review, step by step: [English](docs/GUIDE_EN.md), [Turkish](docs/GUIDE_TR.md); every task: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- The review desk, one plain page for a single review: [docs/DESK_GUIDE.md](docs/DESK_GUIDE.md), in Turkish [docs/DESK_GUIDE_TR.md](docs/DESK_GUIDE_TR.md).
  The review desk was built for v1.0-alpha (the current state of the code, not a release that reached its targets) and was fixed after the alpha freeze, on 22 November 2026. The alpha snapshot, public commit ce8854a on main, stays as it was; the desk fixes are in tags code-2026-11-22-f and code-2026-11-22-g. English by default, Turkish selectable on the page.
  To open it: on Windows run `start_shimmer.bat` and press **Open review desk**. From a command line, with the packages installed (`pip install -r requirements.txt`), run `python scripts/server.py` with `SHIMMER_KEYLESS_LOCAL=1` and `SHIMMER_HOST=127.0.0.1` set (PowerShell: `$env:SHIMMER_KEYLESS_LOCAL = "1"; $env:SHIMMER_HOST = "127.0.0.1"`), then open `http://127.0.0.1:8000/console?view=desk`. `SHIMMER_HOST` must be set: the server's default address is `0.0.0.0`, and keyless mode refuses to start on it. The local backend also needs the review models in the model cache and a CUDA card; without them the server stops at start with a message naming the missing models ([docs/INSTALL.md](docs/INSTALL.md)). The desk checks of the verification gate (620 to 622, 662, 681) use a stand-in pipeline instead, and no review is run.
  Keyless local mode (the desktop starter's default) opens every protected route of the server, not only the desk, to any program or user on this computer; other computers are refused. Keyless for local trial only (loopback); a non-local address needs the token.
- Results, testing rules and how to reproduce them: [docs/RESULTS.md](docs/RESULTS.md)
- Limitations, privacy and access: [docs/LIMITATIONS.md](docs/LIMITATIONS.md), [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md)
- Agents, output files, server routes and settings: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md)
- Contributing: [CLAUDE.md](CLAUDE.md) and the founding design, [genesis.md](genesis.md)

## Future directions

The knowledge graph is off by default. In a development measurement, a graph built from each document's
headings proposes new passage pairs on only 12 of 60 untouched ContraDoc documents (44 have
a single section; a count without a model). The beta plans a graph of entities and events
that grows as documents arrive, with entity merging and attribute-conflict pairing, measured
on and off. Details: [docs/LIMITATIONS.md](docs/LIMITATIONS.md#future-directions).

The negotiation benchmark will measure advice quality directly: whether advice follows the
party's own recorded position, respects its red lines, rests on the right article and
proposal, and quotes the party's own words, with one scoring rule for every arm. M4 and M10
measure prediction of what happened next, not advice quality (issue #351).

## Citation and licence

Cite with [CITATION.cff](CITATION.cff). MIT licence ([LICENSE](LICENSE)). Version:
[VERSION](VERSION); changes: [CHANGELOG.md](CHANGELOG.md).
