# Shimmer v1.0-beta release note (DRAFT, not published)

Status: draft for the operator. Nothing here is published, tagged or pushed. Blanks in [FIGURE: what, source to read] form are filled from the cited record; points in [CONFIRM: what] need the operator's decision. The scope below is read from the GitHub milestone v1.0-beta (state at drafting; every OPEN item is [CONFIRM: done, moved or dropped before the tag]).

---

## Shimmer v1.0-beta

Release date: [CONFIRM: date]. Release commit and tag: [FIGURE: commit hash and tag, from the release step of issue #333]. Gate status at that commit: [FIGURE: verify gate total and pass count, and the machine it ran on, from the gate report at the tag]. Package version: [CONFIRM: whether VERSION and CITATION.cff stay at the development value, as in the alpha, or change].

### What this is

Shimmer reviews documents against rules that a person writes down, and advises on drafts across the rounds of a negotiation. It runs on open-weight models, on a rented GPU or your own machine. Code decides whatever it can compute; what a model wrote is shown and marked as not checked. Proposed changes come back as a Word file with tracked changes, for a person to accept or reject. Privacy outranks every other rule.

v1.0-beta follows v1.0-alpha (22 November 2026) and comes before v1.0.

### What is in this release

Which Shimmer
- Plain Shimmer (frozen at commit e9cccd28): the review pipeline alone, kept as a baseline for reproducing earlier figures.
- Quote-checked Shimmer (from 2 December 2026): the pipeline, a Python check that each finding's quotes appear word for word in the document, and the bare model's answer where no finding passes that check; one setting chooses it (`system` in `config/shimmer_system.json`).
- New Shimmer: quote-checked Shimmer with the negotiation advisor's fixes (each party's own position block per proposal, red lines as a hard rule, a check that reasoning and quotes rest on the right party, article and proposal), built and switched off until measured.

Review desk and install
- A Turkish guide and a Turkish desk beside the English ones (#337, closed).
- The review desk on a laptop without the local model (#334) and six small desk faults fixed (#338).
- [CONFIRM: whether keyless local mode, the desktop starter's default in the alpha, is unchanged; credentials and the desk access key stay in v1.1, #340].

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
- [CONFIRM: each line in this group against D-1243 (tests already measured in the beta are not measured again; only work never measured is measured in the beta) and the milestone state.]
- Targets and tests written before results, and the new set design (the pre-registration chain, #329; docs/loop/stages/BETA_PREREG.md).
- New validation, pilot and test sets for the next measurements (#319). Set sizes for the beta: negotiation validation 40 items and pilot 24 items. The 0.60 bar for agreement between labellers (kappa) is unchanged; it is read on the 24-item pilot, a small sample. [CONFIRM: sizes still hold after D-1243.] No synthetic item enters a final test, and there is no negotiation final test in the beta.
- A larger SciTab set and an extra table-claim set as development material, with the threshold written before a clean run (#330).
- Reading the validation set and measuring negotiation on the new sets (#331).
- Test sets are now produced with an open model on a rented machine (#320).
- A knowledge graph update curve over three or more points (#336).

Tools for rented machines (review output is unchanged)
- Fixes to the tools that start and clean up rented machines (#327, #339, #328, #343).

Process
- Two code freezes with a full check during the beta (#332).
- Final gate, clean install, version, tag and release text (#333).
- Gate checks: [FIGURE: number of checks in CHECKS, from scripts/verify_session1.py].

### What changed since the alpha

- [FIGURE: other user-visible changes since 22 November 2026, one line each with decision ids, from docs/loop/DECISIONS.md]
- [CONFIRM: any bundles that need a re-seal after the release commit, per CONTROLLER-BINDING]

### Measured results

Summary only; full tables and sources go in the README section "First results" and docs/RESULTS.md. Every figure names its Shimmer version, and no figure is compared across versions.

- Negotiation pilot (24 items), agreement between labellers (kappa) against the 0.60 bar: [FIGURE: value with interval and the sample-size statement, from the pilot score report]. Version: [CONFIRM: plain Shimmer e9cccd28, quote-checked Shimmer (commit) or new Shimmer (commit)].
- Negotiation validation (40 items), conflict with the advised party's position (overall and its meaning part) and F1 on the conflict class itself: [FIGURE: values, from the validation score report]. Version: [CONFIRM: plain Shimmer e9cccd28, quote-checked Shimmer (commit) or new Shimmer (commit)].
- SciTab development set with the larger set (#330): [FIGURE: macro-F1 with its range (the 95 percent interval) and baseline, from the scorer report]; cell-claim threshold: [FIGURE: value and the record it came from, or "not chosen"]. Version: [CONFIRM: plain Shimmer e9cccd28, quote-checked Shimmer (commit) or new Shimmer (commit)].
- ContraDoc development set: [FIGURE: accuracy with the scorer's default counted and model-only, from the scorer report]. Version: [CONFIRM: plain Shimmer e9cccd28, quote-checked Shimmer (commit) or new Shimmer (commit)].
- Items where the system gave no answer and the scorer used a default: [FIGURE: counts per benchmark and the empty-answer tags, from the score reports]. Version: [CONFIRM: as for each figure above].
- Untouched-item results of the alpha (plain Shimmer, alpha, commit f1d58f93), listed apart and not compared with the beta figures: [FIGURE: values from docs/RESULTS.md, seen and untouched items apart].
- Sealed and development runs: [FIGURE: which figures are sealed, and the machine type]. Version: [CONFIRM: per figure].

Figures on material seen during development do not show accuracy on unseen documents. [CONFIRM: whether any beta figure is on untouched items.]

### Known limits

The beta is a freeze of the code; version 1.0 measures the finished system on every test. See the README section "Roadmap and current limits" and docs/LIMITATIONS.md. In short: [FIGURE: current limits list from docs/LIMITATIONS.md]; negotiation validated on synthetic and public items only, on small sets; [FIGURE: machine type used].

### Upgrade and use notes

- Python 3.12; install and quickstart as in the README. A clean install following the guide is tested in issue #333 ([FIGURE: result and measured times]).
- [CONFIRM: still true] To reproduce the measured runs, pass `--execution-topology report_optimized` with a topology config; the default is `reference_serial`.
- API keys stay outside the repository.

### Not in this release

- The full-set final test (half-size ContraDoc and SciTab) and the negotiation final test: v1.0 (#259).
- Larger negotiation sets (validation 80 with at least 20 per party structure, pilot 40): v1.0.
- Path-count link suggestion on the knowledge graph: v1.1 (#308; [CONFIRM: its milestone is still v1.0-beta though its title says v1.1]).
- The outside-tool comparison of the ontology builder: #265. [CONFIRM: the title of #336 calls it v1.1, but #265's milestone is v1.0].
- Review desk access key, credentials and security: v1.1 (#340). Personal data checks, masking and sensitive mode: v1.1 (#313).
- Speed-ups that cost no accuracy, batched judging calls, parallel machines (#241): listed under milestone v1.0-beta; [CONFIRM: what ships or moves].
- A refused table extraction is never asked again (#321): listed under milestone v1.0-beta; [CONFIRM: ships or moves; if it ships, move this line to "What is in this release"].
- Re-measuring the cloud and bare models on the same items as Shimmer: v1.0 (#292).

### Licence and citation

As in the README. [CONFIRM: licence text and citation entry unchanged].
