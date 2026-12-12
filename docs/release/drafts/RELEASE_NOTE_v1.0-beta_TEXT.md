> Superseded (9 Dec 2026, D-1402): this draft for the release then called v1.0-beta was replaced by docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md (research preview 0.9.0, D-1374); its TO_FILL slots stay unfilled on purpose. Kept as a record only.

# Shimmer v1.0-beta release note (draft text, not published)

Status: draft for the operator. Nothing here is published, tagged or pushed. A slot written TO_FILL(what; source) is filled from the named record after the gate and the readings; nothing is guessed. A slot written CONFIRM(what) needs the operator's word. Two results are still coming and are marked with slots: TO_FILL_C2 (the dev36 rerun C2) and TO_FILL_CAUSAL_FIX1 / TO_FILL_CAUSAL_CONSTRAINED (the causal development steps). All dev36 and causal figures are development figures, never release code claims. Newest result first (G-1346, D-1326).

---

## Shimmer v1.0-beta

Release date: 3 December 2026. Release commit: 935d6673a62369771a1ba5000c6caecbb8af5d3f; tag v1.0-beta (annotated, made locally on this commit after the gate read; no public push or public release without the operator's push word). Gate status at that commit (final gate for #333, rented A10, D-1306): 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348), nothing unexpected and nothing missing, 63 billed minutes, 1.35 USD, termination confirmed. Package version: 1.0.0b1 (VERSION and CITATION.cff change together; the alpha kept 0.1.0.dev8).

### What this is

Shimmer reviews documents against rules that a person writes down, and advises on drafts across the rounds of a negotiation. It runs on open-weight models, on a rented GPU or your own machine. Code decides whatever it can compute; what a model wrote is shown and marked as not checked. Proposed changes come back as a Word file with tracked changes, for a person to accept or reject. Privacy outranks every other rule.

v1.0-beta follows v1.0-alpha (22 November 2026) and comes before v1.0. The beta is a freeze of the code; v1.0 measures the finished system on every test.

### What is in this release

Which Shimmer
- Plain Shimmer (frozen at commit e9cccd28): the review pipeline alone, kept as a baseline for reproducing earlier figures.
- Quote-checked Shimmer (from 2 December 2026): the pipeline, a Python check that each finding's quotes appear word for word in the document, and the bare model's answer where no finding passes that check; one setting chooses it (`system` in `config/shimmer_system.json`).
- New Shimmer: quote-checked Shimmer with the negotiation advisor's fixes (each party's own position block per proposal, red lines as a hard rule, a check that reasoning and quotes rest on the right party, article and proposal), built and switched off until measured.
- Coherent advice (NEG-COHERENT-A, check 845): a strategy line, a reason-first block and a links block for the negotiation advisor, all off as shipped; its development run C1 was made at commit 8b0e1adb, and its figures carry that commit as their version (D-1243), not the release commit. The bar was not met in that run (see Measured results).
- Assembled advice (NEG-ADVICE-ASSEMBLE-A, check 846): one document per item built by Python from a saved advice answer, every part marked by who supplied it, with a Word view.

Review desk and install
- A Turkish guide and a Turkish desk beside the English ones (#337, closed).
- The review desk on a laptop without the local model (#334) and six small desk faults fixed (#338).
- Keyless local mode, the desktop starter's default in the alpha: CONFIRM(unchanged); credentials and the desk access key stay in v1.1 (#340).

Negotiation
- Red lines the operator gives (the party's mandate), used together with red lines read out of the document text, with items that test them (#278, #335).
- A counterfactual step in the negotiation game: other tables and the acceptance rule in the prompt (#312).
- Flagging legally significant changes between source and proposed text (#309).
- A check that the scorer reads a known sample correctly, and a warning when too many answers go unread (#326, closed); earlier synthetic negotiation figures re-scored after deduplication (#324, closed).
- The negotiation benchmark measures whether a system can predict, from the history, what happens to each proposal in the next round; see the README section "The negotiation benchmark".

Table claims and reasoning
- An operator rule can declare a table or passage comparison when one needs it (#323).
- Stepwise reasoning steps that ran to their output cap are no longer labelled as crashed (#322).
- The scorer reads SciTab development-detection bases as answered or unanswered correctly (#325, closed).

Measurement and sets
- Each line in this group is CONFIRM(against D-1243: tests already measured in the beta are not measured again; and the milestone state).
- Targets and tests written before results, and the new set design (the pre-registration chain, #329; docs/loop/stages/BETA_PREREG.md).
- New validation, pilot and test sets for the next measurements (#319). Set sizes for the beta: negotiation validation 40 items and pilot 24 items (CONFIRM: still hold after D-1243). The 0.60 bar for agreement between labellers (kappa) is unchanged; it is read on the 24-item pilot, a small sample. No synthetic item enters a final test, and there is no negotiation final test in the beta.
- A larger SciTab set and an extra table-claim set as development material, with the threshold written before a clean run (#330).
- Reading the validation set and measuring negotiation on the new sets (#331).
- Test sets are now produced with an open model on a rented machine (#320).
- A knowledge graph update curve over three or more points (#336).

Tools for rented machines (review output is unchanged)
- Fixes to the tools that start and clean up rented machines (#327, #339, #328, #343), and a rented full-gate kind (`suite_launch` kind gate).

Process
- Two code freezes with a full check during the beta (#332).
- Final gate, version, tag and release text (#333). The clean install from the README alone moves to v1.0 with #211 and #155 (D-1310 record of 3 December 2026, entry of 14:14); CONFIRM(this wording).
- Gate checks: 636 in `scripts/verify_session1.py` at the release commit; 619 PASS, 6 SKIP, the 11 known reds only.
- Rules added on 3 December 2026 (docs/loop/RULES_20261201.md): rule 30 (a reasonable rationale, criterion (e), is read by two independent blind readers), rule 31 (a justified abstention counts beside the score; v1.0, not built in this release), rule 32 (a smoke gate before every paid run; `tools/loop/smoke_gate.py`, merged after the beta push, so not in the tagged tree).

### What changed since the alpha

- TO_FILL(other user-visible changes since 22 November 2026, one line each with decision ids; docs/loop/DECISIONS.md).
- Re-seal: none. No sealed bundle is launched from this release (D-1234); CONFIRM(still true at the tag).

### Measured results

Summary only; full tables and sources go in the README section "First results" and docs/RESULTS.md. Every figure names its Shimmer version, and no figure is compared across versions.

- Negotiation pilot (24 items), agreement between labellers (kappa) against the 0.60 bar: TO_FILL(value with interval and sample-size statement; pilot score report). Version: TO_FILL(plain Shimmer e9cccd28, quote-checked Shimmer or new Shimmer, with commit).
- Negotiation validation (40 items), conflict with the advised party's position (overall and its meaning part) and F1 on the conflict class: TO_FILL(values; validation score report). Version: TO_FILL(as above).
- SciTab development set with the larger set (#330): TO_FILL(macro-F1 with 95 percent interval and baseline; scorer report); cell-claim threshold: TO_FILL(value and its record, or "not chosen"). Version: TO_FILL.
- ContraDoc development set: TO_FILL(accuracy with the scorer's default counted and model-only; scorer report). Version: TO_FILL.
- Negotiation advice, dev36 set (26 prompts, P26, development). Newest result first.
  - TO_FILL_C2: the dev36 rerun C2 (new Shimmer, same 26 items and seed, after the cause study of D-1326): scorer figures (a), (b), (d), (g); the blind reading by three readers; whether coherence and strategy are kept while logic, source and reasonable rationale reach at least the pre-fix level (13, 19, 6 of 26). Version: new Shimmer C2, TO_FILL(commit).
  - Scorer, new Shimmer C1 `8b0e1adb`: (a) M1 symmetric 0.575 (69 of 120), (b) own position 0.575 (69 of 120), (d) bar 0.717 (86 of 120), line (f) holds (0 inconsistent of 150 pairs), (g) no advice 0.177. The development bar was not met (a, b, d and line g). Beside it, bare model B1 (a) 0.350, (d) 0.283; cloud model (a) 0.783, (b) 0.792, (d) 0.833, references only. C1 against B1, paired with items as clusters: (a) +0.225 [0.071, 0.368], (d) +0.433 [0.245, 0.594].
  - Blind reading of C1, three Opus readers, majority, yes counts of 26 items per arm (a one coherent advice, b logical, c real strategic advice, d right party, article and source, e reasonable rationale): new Shimmer C1 `8b0e1adb` 25, 5, 16, 13, 4; before-fix new Shimmer `814ce7f8` 0, 13, 0, 19, 6; bare model B1 0, 9, 0, 9, 4; cloud model 0, 23, 9, 20, 12. No three-way split.
  - Before the fix, new Shimmer `814ce7f8`: scorer (a) 0.617, (b) 0.625, (d) 0.392, (g) 0.171. C1 against it, paired: (d) +0.325 [0.150, 0.488], (a) -0.042 [-0.142, 0.056], (b) -0.050 [-0.160, 0.052].
  - Reading, as found: C1 gives one strategic advice per item far more often (a 25 and c 16, against 0 and 0 before the fix). Its sentences are judged less logical (b 5 against 13), less often on the right source (d 13 against 19) and less often reasonable (e 4 against 6) than before the fix, while the scorer's (d) figure rose (0.717 against 0.392). Both are reported side by side. Development set, 26 items, joint factors (FACTORS-A); the figures of different versions are not compared as a ranking.
- Causal reasoning, E fields (the causal calculator arm). Development steps, not registered results, not release code. Newest result first.
  - TO_FILL_CAUSAL_CONSTRAINED: the constrained-decoding fix (branch fix/causal-fields-constrained, code e81b90e9, step D-1325): smoke gate result (rule 32), then the 20 CLadder and 20 Corr2Cause validation; the measure is the form-fault rate per set against the fix1 counts below, genuine refusals counted apart. Label: causal E fields constrained, development step, not a registered result. The fix is being validated on 3 December.
  - TO_FILL_CAUSAL_FIX1: the fix1 scoring (label of D-1313, E fields only; runner stopped once on an input check before any figure and was fixed): figures and the shares reasonable on answers and non-answers. Label: causal E fields fix1, development step, not a registered result. Interim form-fault counts, read live on the first five items per set (counts only): CLadder 25 replies, 0 empty, 3 unreadable, 9 computed, 13 refused; Corr2Cause 24 replies, 0 empty, 0 unreadable, 1 cut, 3 without the hypothesis key, 7 computed, 17 refused. Of these, 16 of 25 (CLadder) and 14 of 24 (Corr2Cause) are form faults or unreadable. Root cause: the model does not keep the field contract; the prompt fix did not change that on Corr2Cause, which is why the next step fixes it at decoding. Rule 32 (smoke gate before every paid run) came from this.
- Items where the system gave no answer and the scorer used a default: TO_FILL(counts per benchmark and the empty-answer tags; score reports).
- Untouched-item results of the alpha (plain Shimmer, alpha, commit f1d58f93), listed apart and not compared with the beta figures: TO_FILL(values from docs/RESULTS.md).
- Sealed and development runs: TO_FILL(which figures are sealed, and the machine type).

Figures on material seen during development do not show accuracy on unseen documents. CONFIRM(whether any beta figure is on untouched items).

### Known limits

The beta is a freeze of the code; version 1.0 measures the finished system on every test. See the README section "Roadmap and current limits" and docs/LIMITATIONS.md. In short: TO_FILL(current limits list from docs/LIMITATIONS.md); negotiation validated on synthetic and public items only, on small sets; machine type TO_FILL.

### Upgrade and use notes

- Python 3.12; install and quickstart as in the README. A clean install from the README alone is not tested in this beta; it moves to v1.0.
- To reproduce the measured runs, pass `--execution-topology report_optimized` with a topology config; the default is `reference_serial` (CONFIRM: still true).
- API keys stay outside the repository.

### Not in this release

- The full-set final test (half-size ContraDoc and SciTab) and the negotiation final test: v1.0 (#259).
- Larger negotiation sets (validation 80 with at least 20 per party structure, pilot 40): v1.0.
- Clean install from the README alone (#211, #155): v1.0.
- A justified-abstention bonus beside each benchmark's own score (D-1310): v1.0, pre-registered before any 1.0 run.
- Path-count link suggestion on the knowledge graph: v1.1 (#308; CONFIRM: its milestone).
- The outside-tool comparison of the ontology builder: #265 (CONFIRM: v1.0 or v1.1).
- Review desk access key, credentials and security: v1.1 (#340). Personal data checks, masking and sensitive mode: v1.1 (#313).
- Speed-ups that cost no accuracy, batched judging calls, parallel machines (#241): CONFIRM(ships or moves).
- A refused table extraction is never asked again (#321): CONFIRM(ships or moves).
- Re-measuring the cloud and bare models on the same items as Shimmer: v1.0 (#292).
- The live session, the review interface check and the Lambda file system: not covered here; they will be discussed with the operator after the release.

### Licence and citation

As in the README. MIT licence; cite with CITATION.cff (version 1.0.0b1). CONFIRM(licence text and citation entry unchanged).
