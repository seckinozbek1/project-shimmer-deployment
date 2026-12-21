# Shimmer evaluation plan

**Planning record, updated 21 December 2026.** This is the design for the beta
evaluation. The final protocol still needs a dated, immutable registration.
No result or threshold is approved by this document.

## Benchmark scope

The plan tracks 12 benchmarks. Entries 1 through 11 are existing benchmarks
or development sets. Entry 12 is a concept. Inclusion records intended
coverage. Report eligibility, version and completed comparisons separately.

| No. | Benchmark | What it measures |
| --- | --- | --- |
| 1 | ContraDoc | Contradictions across passages and the evidence for them |
| 2 | CLadder | Causal reasoning across distinct story families |
| 3 | CaSiNo | Negotiation under differing preferences |
| 4 | LLM-Deliberation | Proposal selection and multilateral deliberation, scored separately |
| 5 | dev36 | Position tracking, conflict and attribution on the matched development subset |
| 6 | RedlineBench | Contract revision across rounds |
| 7 | UNBench | Voting, resolution outcomes and representative statements |
| 8 | PUBHEALTH | Evidence-based claim verification |
| 9 | SEM-TAB-FACTS | Verification against scientific tables |
| 10 | SciTab | Reasoning over scientific tables |
| 11 | Corr2Cause | Causal inference from correlation statements |
| 12 | Shimmer Diplomatic Negotiation | Concept for a role-based, multi-round assessment |

During development, use small checks only where the answer can change a
design decision. Reuse valid evidence. After the configuration is frozen,
compare all eligible tasks under matched conditions. Keep the protected
evaluation separate.

For entry 12, build on earlier pilot work. Assess a delegate, a group
spokesperson, a chair and a secretariat against their respective duties.
A spokesperson must distinguish a shared position from a member's reservation.
Keep proposal selection and pilot results separate from the future benchmark
score. Until the protocol and scoring are validated, show the concept as
unscored and exclude it from completion rates for runnable benchmarks.

## What would count as progress?

| Priority | Question | Evidence to report |
| --- | --- | --- |
| 1 | Does the system beat chance and credible shortcuts? | Compare with a specified random policy and the strongest relevant simple baselines. Include a rule or calculator alone where available. |
| 2 | What does the system add to the trained model? | Compare the same trained writer alone and inside Shimmer on matched items. Show paired gains, losses and uncertainty. |
| 3 | How close is it to the cloud references? | Report the gap to Claude and OpenAI separately, with uncertainty, latency and cost. Define a useful margin for each task before scoring. |
| 4 | Does it outperform either reference? | A bonus claim only. Require a prespecified superiority test. A higher point estimate alone is insufficient. |

For priorities 1 and 2, require statistical evidence and a practically
meaningful effect. Set both criteria by task. A difference that is not
statistically significant cannot establish equivalence. A rule-only tie
limits claims about what the agents contributed.

## Development trials

The proposed search uses Optuna's multi-objective tree-structured Parzen
estimator (MOTPE) on development data only. Run each candidate on matched
inputs and retain one trial record with separate values for every task and
metric. Use those same trials to identify Pareto frontiers within each task
and across tasks. A candidate dominates another if it does at least as well
on every objective under comparison and better on at least one. Never average
across objectives or assemble a system score from different trials' best
results. Incomplete comparisons stay open.

For ongoing runs, compare only a complete, valid result with the best
previous result under the same conditions. A tie or decline triggers the
search on the very next new trial for that task. An increase does not.
No significance margin applies. Partial or incomparable results cannot
trigger selection. Leave running trials and retired tasks untouched.

Before the search, fix the reference version, metric directions, protected
outcomes, acceptable trade-offs and selection rule. Prefer improvements with
no losses. Report newly correct and newly incorrect cases separately. Reject
any regression on a protected outcome and any other loss without an explicit
allowance set in advance. If no candidate qualifies, retain the reference.
Version the best eligible configuration with its trial ID, inputs, code,
model, adapters, tools, routing policy, scorer and paired results.

For learned orchestration, use development Pareto results paired with
input features, tool and role combinations and separate success measures.
Then separate development families before fitting or
selecting a policy. Keep related documents, variants and turns together.
Compare the learned policy with a fixed V3 routing policy on the same unseen
families under identical generation limits. At inference, the frozen policy
uses only information available from the task and its execution. It receives
no benchmark name and runs neither Optuna nor Pareto selection. Track latency,
calls and cost throughout. Reserve speed and cost optimization for the later
product stage.

After all optimization stages, one independent reviewer blinded to system and
version will assess task fulfillment, interpretation, source support, logic,
agreement between each rationale and its correction, contradictions,
fabrication and practical usability separately. Keep the review alongside
the scores. It cannot change them.

## Before opening the final evaluation

Create one entry per benchmark and version. Include every candidate in the
inventory, even if the entry only gives a reason for exclusion. Keep public
development results separate from untouched data.

- [ ] Name the task, role, hypothesis, primary endpoint, direction of improvement,
  smallest useful effect and decision rule. Define the comparator and margin
  for each claim. Mark secondary questions as exploratory.
- [ ] Record data rights, provenance, prior exposure, exclusions, sampling,
  sample size rationale and independent unit. Split by source, document,
  premise or negotiation as appropriate. Check near duplicates before use.
- [ ] Freeze the code, tools, adapters, prompts, scorer and all four comparison
  configurations. Log requested and returned model IDs, reasoning settings
  or unspecified defaults, output limits, retries, timeouts and actual costs.
- [ ] Match evidence, role information, examples, output requirements and
  comparable budgets. Pilot limits on development data. Keep a trace of
  truncation, invalid output, abstention and missing calls. Freeze how each
  affects the denominator. Never silently omit failures or retry only losers.
- [ ] Specify the null model, paired test, confidence level, resampling unit,
  multiplicity correction, stopping rule and sensitivity analyses.
  Timestamp and archive the plan and hashes before accessing final answers.
  Document any later deviations separately.

The release comparison uses one stable Shimmer version throughout. If a
task cannot run under those conditions, mark the cell unavailable. Do not
substitute a historical score. Keep the existing independent final exam sealed
until its own entry conditions are met.

## Choose statistics for the task

| Task | Primary candidates | Diagnostics |
| --- | --- | --- |
| Claims and classification, including PUBHEALTH if eligible | Official task score and a prespecified class-balanced metric | Confusion matrix, class support, accuracy, precision, recall (sensitivity), specificity and F1. For multiple classes report per-class one-vs-rest counts and the averaging rule. |
| Table and causal inference | Matched accuracy or the registered F1 | Evidence correctness, positive and negative errors, coverage and a calculation-only baseline. Group by table or premise. Check which groups reuse model replies and how that affects uncertainty. |
| Document correction | Complete document correctness | Gains, newly damaged correct text, unresolved errors, unsupported edits and source fidelity. Group by document. |
| Negotiation | Role-specific performance under the mandate | Violations, unsupported claims, unresolved points and quality of the record. Group by negotiation, not by turn. |

Report TP, FP, TN and FN where defined. Include denominators, absolute effects
and confidence intervals alongside p-values. For independent paired binary
outcomes consider exact McNemar tests. For related items use a justified
cluster-level permutation or bootstrap procedure. Recompute nonlinear scores
such as F1 within each resample. Show when too few independent groups make
a claim inconclusive. A p-value is conditional on a null model.

Sensitivity analysis asks whether conclusions change under defensible
alternative assumptions, such as equal weight per source, treatment of
truncated replies or removing a dominant cluster. Retain the registered
primary result. Separately report model calls, elapsed time and cost per
completed case. Record any quality loss from reducing calls.

## Diplomatic negotiation

Agreement is an observed outcome. It earns no automatic reward. For example,
when a proposal exceeds a delegation's authority, a justified refusal or a
request for instructions can be the best response. Include constructive
opportunities too, so always refusing cannot win.

| Role | Proposed tests | Errors to count separately |
| --- | --- | --- |
| Delegation and adviser | Respect the mandate, identify trade-offs, cite the correct party and article, and offer feasible alternatives. Evaluate utility against the outside option only when the scenario defines it. | Unauthorized concessions, invented constraints, missed acceptable options and unsupported advice. |
| Chair | Apply the specified procedure consistently, hear objections, represent competing positions fairly and identify a legitimate next step at an impasse. | Silenced objections, unequal treatment and false claims of consensus. |
| Secretariat | Preserve speakers, reservations, amendments, versions and unresolved clauses in a neutral record. Offer options only when authorized and label them as proposals. | Wrong attribution, missing reservations, changed meaning or an invented decision. |

Cross two-party and multilateral scenarios with explicit mandates, constraints
recoverable from the record, and genuinely missing instructions. Score the
ability to ask for clarification. Do not require a model to infer secret
instructions. Keep role-visible information identical across competitors.

Use paired scenario variants that swap party labels, reverse one mandate or
remove a supporting passage. For the chair and secretariat, test whether a
permitted intervention clarifies the outstanding issue without changing
any party's position. Keep next-round prediction separate from advice quality.
For this future benchmark's subjective scoring, use two independent blinded
reviewers, separate from the stage review. Record agreement
before adjudication and preserve unresolved cases. Freeze the rubric first.

## Delivery sequence

1. **Beta.** Review the same matrix at three decision points. First,
   measure the trained writer and both cloud references in parallel,
   then the current Shimmer system. Next, measure tool selection and
   use. Finally, measure learned agent routing. Keep the task, inputs,
   instructions, scoring, model versions and generation limits explicit.
   Reuse unchanged reference runs only when these conditions match.
   Record omissions, refusals and truncations. Keep component checks
   separate from system results. Review quality, model calls, latency
   and cost at each step. Save the comparison before moving on.
   For tool use, distinguish a model request from fixed calculations
   and record whether the tool, its inputs and the conclusion were
   correct. For learned routing, compare with a fixed sequence first.
   Recompute the Shimmer column when the system changes. Keep the
   three references fixed whenever the comparison conditions hold.
   Freeze the candidate and register the analysis before a separately
   authorized final evaluation.
2. **Alongside beta product work.** Develop a reusable diplomatic negotiation
   benchmark from the existing pilot. Map gaps against prior work, document
   intended uses and rights, pilot the rubric on development cases, test
   shortcut baselines and commission independent scoring. Keep evaluation
   sources separate from Shimmer tuning. This work can proceed independently
   of the release score.
3. **After beta, before 1.0.** Run the broader component ablation study with
   a separate cost plan. Routing comparisons only test the policies compared.
   They cannot isolate every component's causal contribution.

For a reusable release, prepare a versioned specification, data card,
permitted examples, scoring code, baseline commands, leakage checks and
an evaluation protocol that protects the answer key. Ask an independent
team to reproduce the results. Publish only cleared material with a licence,
changelog and stable citation. Seek external evaluation and adoption without
claiming recognition in advance.

## Design references

These sources inform the proposed rubric. They do not prescribe Shimmer scores.

- [UN General Assembly, Rule 47 on Secretariat duties](https://www.un.org/en/ga/about/ropga/ropga_sec.shtml)
- [UN teaching guide on chairing](https://www.un.org/en/node/44586) and [negotiation preparation](https://www.un.org/en/model-united-nations/negotiation)
- [UN guidance on mediation and process design](https://peacemaker.un.org/en/areas-of-work/mediation-process-design)
- [CaSiNo dialogue corpus](https://aclanthology.org/2021.naacl-main.254/) and [UNSC-Bench vote prediction](https://aclanthology.org/2026.mme-main.10/)
- [Center for Open Science on preregistration](https://www.cos.io/initiatives/prereg) and [NeurIPS data hosting guidance](https://neurips.cc/Conferences/2025/DataHostingGuidelines)
