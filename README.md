# Project Shimmer

Shimmer helps a reviewer check a document against written rules, reference
material and earlier drafts. It shows the passages behind each finding and
proposes changes for a person to accept or reject. The source stays intact.

**Research preview 0.9.0** · [Install](docs/INSTALL.md) · [First review](docs/GUIDE_EN.md) · [Türkçe rehber](docs/GUIDE_TR.md) · [Research results](docs/RESULTS.md)

## A review in practice

Suppose a draft changes a reporting deadline from 60 days to 30. A reviewer
needs to answer three different questions.

| Question | What to look for in Shimmer |
| --- | --- |
| What changed? | The earlier and current values, with a reference to the earlier passage. |
| Does the change matter? | The applicable rule or recorded negotiating position and the text that supports the finding. |
| What should I do? | A proposed amendment where the evidence supports one, or an unresolved question for review. |

A change alone does not establish a violation. For example, a shorter deadline
may be acceptable under the reviewer's rules. In negotiations, the reviewer
can also export advice as a Word draft with tracked changes and comments.

## Start with one document

1. Check the [hardware and model requirements](docs/INSTALL.md) and install Shimmer.
2. Prepare a document, its references and [the rules you want checked](docs/INPUT_FORMAT.md).
3. On Windows, run `start_shimmer.bat` and select **Check and start**.
   If the browser does not open, select **Open review desk**. When you finish,
   select **Stop Shimmer** in the launcher.
   For other launch options, see the [desk guide](docs/DESK_GUIDE.md)
   or [Türkçe inceleme kılavuzu](docs/DESK_GUIDE_TR.md).
4. Check the selected processing mode before starting. Follow a finding back
   to its source and review any proposed wording before using it.

**Access and privacy.** Start with non-sensitive material. Cloud processing
sends document text to configured providers and may incur charges. Keyless
local mode gives other programs and users on the same computer access to
protected routes. Keep it on loopback. Review the [privacy limits](docs/LIMITATIONS.md)
and [threat model](docs/THREAT_MODEL.md) before connecting other users.

## How Shimmer checks its work

Shimmer defines [19 specialized agent roles](docs/RUNTIME_REFERENCE.md#specialized-agent-roles).
The task and review rules determine which roles take part. For example, a
verifier checks a draft against its source, while a citation resolver tracks
down references. Several roles can use the same model.

Python handles arithmetic and structured comparisons. Model roles interpret
passages and review proposed changes. The review record distinguishes computed
checks from model judgments and keeps uncertain findings visible. The operator
controls the rules and approves changes to the [constitution](genesis.md).

The desktop launcher and review desk run the review pipeline. Some published
experiments also checked quotations against the source and used a direct model
answer when no finding passed. Those experiments combined two runs. Their
scores describe that configuration, not a single run from the desk.

## Development status, 21 December 2026

The evaluation plan lists 12 tasks. Stage 1 covered the ten active
development tasks. V2 trials
explore how tools help the reviewer. V3 trials explore which roles to
use and how to carry evidence into the final answer. Both are experiments.
The desktop product does not automatically run these configurations.

### Example for a negotiation review

Suppose a new draft allows 30 days for payment. The previous draft
allowed 15 days, and the team's recorded position allows up to 20.
A reviewer can compare the drafts and inspect the cited passages.
Before accepting 30 days, objecting or proposing 20, the reviewer checks
the source of each figure and who can authorize an exception. The choice
and any commitment remain with the people negotiating.

## What the evidence shows

### Stage 1 development results, 21 December 2026

The [comparison](docs/RESULTS.md#stage-1-development-results-21-december-2026)
covers seven development tasks and three small adaptations. Shimmer
answered 111 of 125 Corr2Cause questions correctly, compared with six for
the trained writer alone. On both offer tasks, Shimmer fell back to the
writer every time. On dev36 it matched fewer positions than the writer
(51/120 versus 61/120). Requiring a correctly formatted rationale citation
left 49/120 for Shimmer and 19/120 for the writer. Citation format alone
does not establish that the passage supports the decision.
On table decisions, Shimmer matched the trained writer at 21/33 on
SciTab and 13/34 on SEM-TAB-FACTS. Requiring supporting evidence
reduced the Shimmer scores to 11/33 and 6/34, respectively.
The final evaluation remains sealed.

### Historical development snapshot, 20 December 2026

The [development table](docs/RESULTS.md#development-snapshot-20-december-2026)
then contained 20 of 44 planned scores across 11 tasks and four systems. Only
Corr2Cause had results for all four. On the same 11 ContraDoc stories,
Claude identified the correct contradiction label in nine cases and GPT
in seven. This small pilot does not establish a ranking.

On 125 Corr2Cause questions, Shimmer answered 111 correctly, GPT-6.2 Sol
112 and Claude Opus 5.5 103. The trained writer alone answered six
correctly and left 119 undecided. The rule engine alone got 110 right.
Most of the gain came from calculation. A one-question gap does not
establish a reliable ranking.

The trained writer got 21 of 33 SciTab decisions and 13 of 34
SEM-TAB-FACTS decisions right. Claude scored 29 and 28 on those
same groups, GPT 24 and 31. Shimmer's document indexing stopped
before it could complete either table pilot. Comparable system scores
were unavailable in that snapshot.

In a separate offer-selection check, a fixed calculator picked the best
visible option 24 times in 24 decisions. The writer picked it 10 times.
When offered the calculator, the writer never requested it.

See the [20 December comparison and earlier results](docs/RESULTS.md#development-snapshot-20-december-2026)
for output limits, refusals, evidence requirements and missing scores.
The final evaluation remains sealed.

### Earlier negotiation evaluation, 3 December 2026

In a December 2026 evaluation on 40 synthetic negotiation items, Shimmer's
advice matched the next round more often than the direct model's advice.
The cloud reference scored highest on both measures.

| Measure | Model alone | Quote-checked Shimmer | Cloud reference |
| --- | ---: | ---: | ---: |
| Advice matched the next round | 0.404 | 0.462 | **0.532** |
| Open point prediction | 0.332 | 0.322 | **0.518** |

Against the model alone, Shimmer gained 0.058 on the first measure
(95% interval +0.007 to +0.124). The second difference was inconclusive. Predicting
the next round tells us little about whether a party should accept a proposal.
The cloud reference also shares a model family with the systems that wrote
and labelled the examples.

See [results by version](docs/RESULTS.md) for document, table, causal and
negotiation evaluations, including coverage, scoring changes and failed
comparisons. [Evaluation lessons](docs/LESSONS.md) explain how those findings
changed the tests.

## Roadmap

| Stage | Intended outcome |
| --- | --- |
| **Beta** | One reviewer can set up a review, inspect evidence and export the result in a single workspace. Developers can integrate Shimmer through a documented API and an installable Python package. |
| **1.0** | Teams can deploy Shimmer for multiple users with managed access, role permissions and privacy and masking policies tailored to their environment. |

The [installable Python client](python_client/README.md) reads run status,
findings and exports from an existing authenticated server.

The first stage started with the trained writer and two cloud
references, then measured Shimmer on the same development items.
We reuse a reference result only when the inputs,
model, instructions, generation settings and scoring still match.

The [development protocol](docs/EVALUATION_PLAN.md#development-trials)
and [issue #382](https://github.com/seckinozbek1/project-shimmer-deployment/issues/382)
describe matched trials and evaluation on held-out families. We use Optuna's
multi-objective TPE (MOTPE) for development proposals. A proposal alone
does not establish an improvement. Only a complete, valid, matched result
that ties or falls below the previous best triggers search on the next new
trial for that task. Gains, partial results and incomparable runs do not
trigger it. We will compare Pareto frontiers within and across tasks, keeping
each metric separate and prioritizing gains without losses. We will test learned
routing on separate source families against a fixed V3 policy. The training data
will link development Pareto results to input features, tool and role
combinations, and individual success measures. Production
routing will use neither benchmark names nor the search procedure.
After all optimization stages, one independent reviewer blinded to system identity will
report quality issues without changing scores. We will record runtime
and cost throughout and optimize them later during product development.

The [evaluation plan](docs/EVALUATION_PLAN.md) puts chance and shortcut
baselines first, then the gain over the trained model and the gap to each
cloud reference. Outperforming a cloud model is a bonus. Register the tests
before final scoring. Negotiation quality depends on the role and mandate,
even when talks end without agreement.

The [12-benchmark plan](docs/EVALUATION_PLAN.md#benchmark-scope) covers 11
existing benchmarks and one concept under development. The twelfth, Shimmer
Diplomatic Negotiation, will assess how participants handle mandates,
objections and the written record across a negotiation. Its design builds
on earlier pilot work. It has no benchmark score yet.

The full component ablation study follows beta and precedes 1.0.

## Documentation

- [Operator guide](docs/USER_GUIDE.md) and [runtime settings and API routes](docs/RUNTIME_REFERENCE.md)
- [Review method](docs/METHOD.md) and [known limitations](docs/LIMITATIONS.md)
- [Training input checks](tools/runpod_jobs/roles_train_checks.py) for provenance, exclusions and held-out data separation
- [Version](VERSION), [changelog](CHANGELOG.md), [citation](CITATION.cff) and [MIT licence](LICENSE)
