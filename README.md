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
3. On Windows, run `start_shimmer.bat` and select **Open review desk**.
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

## What the evidence shows

### Development snapshot, 19 December 2026

On 125 Corr2Cause development questions, the latest Shimmer configuration
scored 111/125 (88.8%), down from 119/125 (95.2%). The rule engine alone
scored 110/125 in the latest run. The system left 12 questions undecided.
On SciTab, an earlier system answered 29 of 33 questions correctly, up
from 17 for the writer alone. On SEM-TAB-FACTS, an earlier candidate
regressed to 7 of 20. The new local table runs have no verified scores yet.

In a separate offer-selection check, a fixed calculator picked the best
visible option 24 times in 24 decisions. The writer picked it 10 times.
When offered the calculator, the writer never requested it.

On the same 21 choices where both writer routes respected the limits,
the optional route left more points on the table despite picking more
top offers overall.

These checks used different configurations. See the [development results and
coverage](docs/RESULTS.md#development-snapshot-19-december-2026) for the
comparison conditions, failures and unmeasured tasks.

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

The beta research plan compares a fixed sequence of model calls with one
that learns when to request another review. Measure quality, latency, call
count and cost together. Check that faster routes preserve earlier gains.

Once the configuration is stable, compare the same trained model alone and
inside Shimmer with Claude and OpenAI across the benchmark suite. Use the
same examples, information, scoring and comparable budgets within each task.
Report missing comparisons explicitly and keep the final evaluation separate
from development.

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
