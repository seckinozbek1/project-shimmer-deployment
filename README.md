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
not used yet. On those sets it is at the bare model's level, not shown above it, and part of its answers are
the bare model's. For now the two parts run side by side and are combined after both ran: a single review run
from the launcher or the desk is the pipeline part only. Plain Shimmer, the pipeline alone, is kept only as a
frozen baseline for reproducing earlier figures. Details: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md).

**Status: research preview (3 December 2026), version 0.9.0, tag v0.9-preview (the public export of the code gated at commit 935d6673a62369771a1ba5000c6caecbb8af5d3f). A development prototype, published on GitHub on 2 November 2026.**
The research preview is a freeze of the code, not a release that reached its targets; the beta measures the finished system on every test, and 1.0 follows. v1.0-alpha (22 November 2026) is kept as frozen as v1.0-alpha-freeze-f. The verify gate at the release commit: 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds (rented A10, 63 minutes).

## First results

These are first results on development and validation material. The final test
set has not been run, and no figure here shows accuracy on unseen documents.

| Task | Set | Shimmer | Shimmer version | Bare model / cloud model (references only) |
|---|---|---|---|---|
| Contradictions (ContraDoc) | 15 development documents | contradiction F1 0.615 | plain Shimmer, code of 18 November (before the e9cccd28 freeze) | not measured on these items |
| Contradictions (ContraDoc) | 40-document steering subset, older code | accuracy 55.0 % (26 of 40 undecided); does not count (void on integrity), below both bars | plain Shimmer (`426ef44c`, before the e9cccd28 freeze); references: reference, not Shimmer (bare local model, cloud model) | 52.5 % / 90.0 % |
| Table claims (SciTab) | 47 development claims | macro-F1 0.776 (2 classes), 0.517 (3 classes) | plain Shimmer (cell step N1 `31b7d319`, before the e9cccd28 freeze) | not measured on these items |
| Table claims (SciTab) | 78-claim steering subset, older code | 0.190 (every claim undecided); does not count (void on integrity), below both bars | plain Shimmer (`426ef44c`, before the e9cccd28 freeze); references: reference, not Shimmer (bare local model, cloud model) | 55.8 / 81.7 |
| Negotiation advice | dev36 development set, 26 items, replay of the stored C2 and C1 answers with unsupported entries kept and marked instead of dropped (development measurement, fix chosen after results were seen) | C2 (a) 0.692, (b) 0.717, (d) 0.833 (dropped: 0.558, 0.583, 0.683); C1 (a) 0.717, (b) 0.717, (d) 0.917 (dropped: 0.575, 0.575, 0.717); the dropped replay reproduces the stored scores exactly; no red-line violations; its pass line held | new Shimmer C2 and C1 with the restore switch | as for C1 |
| Negotiation advice | dev36 development set, 26 items, rerun C3 (cause-study wording fix) | (a) 0.558, (b) 0.558, (d) 0.733; its blind-reading pass lines (logical at least 9, reasonable rationale at least 6 of 26) were not met; its guards held (no red-line accepts, (d) above 0.65) | new Shimmer C3 | as for C1 |
| Negotiation advice | dev36 development set, 26 items, rerun C2 | (a) 0.558, (b) 0.583, (d) 0.683; its pass line asked (d) at least 0.70, so it was not held | new Shimmer C2 `ce57a0e1` | as for C1 |
| Negotiation advice | dev36 development set, 26 items, coherent advice C1 | (a) 0.575, (b) 0.575, (d) 0.717, (g) 0.177; development bar not met | new Shimmer C1 `8b0e1adb` | B1 (a) 0.350, (d) 0.283; cloud (a) 0.783, (b) 0.792, (d) 0.833 |
| Negotiation advice | dev36 development set, 26 items, before the fix | (a) 0.617, (b) 0.625, (d) 0.392 | new Shimmer `814ce7f8` | as above |
| Causal reasoning (CLadder) | dataset's background sentence added to the input, 144 items | not measured (the causal calculator's smoke check failed) | development step | bare model 26 of 144 right (0.181) against 35 of 144 (0.243) on the old input; it answered fewer items (no answer 89 to 106, exact paired p 0.016) and was not more accurate (p 0.20); cloud not measured |
| Causal reasoning (Corr2Cause) | development step, fix2, 30 items never read before | causal calculator 4 right, 0 wrong, 26 no answer; quote-checked Shimmer 4 right | development step, not a registered result, not release code | bare model 0 right (no answer on all 30); cloud not measured |
| Causal reasoning (CLadder) | development measurement, rationale wording fix, the same 20 items as fix1 (fix chosen after results were seen) | causal calculator 3 right, 3 wrong, 14 abstained (fix1 on the same items: 7 right, 1 wrong, 10 abstained, 2 no reply); a step back | development step, not release code | bare model 3 right, quote-checked Shimmer 5 right on the same items; cloud not measured |
| Causal reasoning (Corr2Cause) | development measurement, rationale wording fix, 20 items (fix chosen after results were seen) | causal calculator 5 right, 2 wrong, 11 abstained, 2 no reply (2 of 40 calls never ran on the machine and count as wrong) | development step, not release code | bare model 0 right (abstained on all 20), quote-checked Shimmer 5 right; cloud not measured |
| Contradictions (ContraDoc) | development measurement, sentence-split fix, 6 documents never run before, before and after the fix | no success figure: the pre-registered quote-checked reading needs a bare-model pass and this try ran Shimmer only; all 12 document runs ended clean and the split made 10 cuts after against 9 before | development step, not release code | not measured |
| Causal reasoning | development step, constrained decoding (E fields) | no separate result recorded in this release | development step of D-1325, not a registered result, not release code | not measured |
| Causal reasoning | development step, fix1 (E fields) | causal calculator 12 of 60 right on CLadder and 12 of 60 on Corr2Cause; quote-checked Shimmer 20 and 13 (interim form faults: 16 of 25 CLadder, 14 of 24 Corr2Cause) | development step of D-1313, not a registered result, not release code | cloud not measured |
| Negotiation advice | 18-item development pilot | conflict macro-F1 0.629 (was 0.419); conflict class 0 | plain Shimmer, saved answers re-scored on 18 November; references: reference, not Shimmer (bare local model, cloud model) | 0.217 / 0.648 (14 items) |

Figures from different Shimmer versions are not compared. Rows labelled development measurement were chosen or
measured after earlier results were seen; they are not confirmatory results. A planned two-by-two causal test
(rationale on or off, a named decline path on or off) was not run: the code has no model-side decline path to switch,
and the rationale field is a fixed part of the decoding, so the test needs a code change first (planned for the beta).

Blind reading of the dev36 answers (three readers, majority, yes counts of 26 items: one coherent advice, logical,
strategic, right source, reasonable rationale): C1 25, 5, 16, 13, 4; before the fix 0, 13, 0, 19, 6; bare model B1
0, 9, 0, 9, 4; cloud model 0, 23, 9, 20, 12. C1 gives one coherent advice far more often but is judged less logical and
less often on the right source than before the fix. A later reading of the same kind (yes counts of 26: coherent,
logical, right source, reasonable rationale): C3 26, 4, 11, 4; C2 23, 5, 9, 4; before the fix 12, 10, 19, 6; and from
the reading before it, cloud model 24, 22, 15, 12 and bare model 23, 6, 6, 4. The readers drift a lot between
readings (the before-fix arm's coherence moved from 24 to 12), so a sturdier paired reading is planned for the beta.
On the automatic scores Shimmer is 12 to 17 points behind the cloud model; the project's line is at most 10 points
behind. The causal rows are development steps, not registered results. The registered CLadder figures carry the
note "graph withheld: 84 of 144 items not decidable from the input" and are kept on their own row in
[docs/RESULTS.md](docs/RESULTS.md).

Under the project's own rules the steering-subset run (quick subset 0127b080) does
not count: it is void on integrity, with many items left undecided, and it is well
short of both bars (at least 10 points above the bare model, at most 10 below the
cloud model: D-842, 5 points until 20 November 2026). Every measured Shimmer run so far used local open-weight models; the
cloud model figures are references only.

Shimmer found none of the negotiation pilot's 12 conflicts. The fix was measured on the
26-item dev36 set (C1 `8b0e1adb`): the development bar was not met. The reruns C2 and C3 did not pass their pass lines either and are reported as they are. Sources, dates and conditions for every
figure: [docs/RESULTS.md](docs/RESULTS.md).

## How figures are checked

Every figure is checked before it is written: if more than 5 percent of the items lack the system's own answer
(empty, a default, or withheld), the figure is refused (`tools/coverage_check.py`). Each figure carries a
label-permutation test (`tools/chance_test.py`). Confidence thresholds are fixed before the measurement they govern;
where one was chosen afterwards, it was chosen on development items only and is labelled so. A proxy reading, such
as the model's most likely answer read from saved probabilities, is labelled and never reported as the system's own
figure. Rules and their origin: [docs/LESSONS.md](docs/LESSONS.md).

## Fine-tuned local models

Shimmer's local models are also fine-tuned on labelled examples. Qwen2.5-7B-Instruct (the producer, the main
reading agent), Phi-3.5-mini-instruct (the auditor, a LoRA with a four-class classification head) and Phi-4 (the
judge) have each been trained with a LoRA adapter on a frozen 4-bit quantised copy of the model (the QLoRA
method). The producer and auditor adapters use rank 8, alpha 16 and dropout 0.05 on NF4 bases, and the
producer's loss is computed on the answer tokens only. The training scripts are
`benchmark/baselines/producer_train.py`, `auditor_train.py` and `judge_train.py`. On 1 December 2026 a
further Phi-4 adapter was trained by supervised fine-tuning, and a reinforcement-learning (GRPO) adapter was
then trained from it ([its pre-registration](docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md)). The producer's
checkpoint 168 and the auditor's checkpoint 896 are pinned by hash in `config/final_models.json`.

Pass marks are set before a tuning run is scored: 27 thresholds in
`benchmark/first_tuning_experiment_v1/README.md`, the producer's selection gates in
`tuning/producer_v3/experiment.json` (frozen in `freeze.json`), the judge's bar in `docs/loop/stages/C_BAR.md`,
and the Phi-4 adapter's pre-registration. The results, as recorded:

- Producer: a later training attempt on checkpoint 168's recipe did not meet one of its pass marks as written
  ([docs/loop/LESSONS.md](docs/loop/LESSONS.md), L-12).
- Auditor: checkpoint 896 is pinned with its quality gates recorded as not passed (`config/final_models.json`).
- Phi-4 judge: of two checkpoints in its second attempt, one passed its pass marks in an in-sample reading; it
  stayed below the bare model with reasoning on SciTab (LESSONS, L-11).
- Phi-4 adapter of 1 December 2026, development data: outside Shimmer, 0.8583 accuracy against 0.7895 for plain
  Shimmer on 247 SEM-TAB table statements
  ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Loaded inside Shimmer, its
  first pre-registered reading was ruled not valid by its own rule: 43 of 47 items completed, and the reply
  records did not carry the adapter's identity. A valid reading inside Shimmer is not measured in this release.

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
