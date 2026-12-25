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

## Development results, 25 December 2026

Shimmer scored 91 on Corr2Cause, ahead of both cloud models at 71 and 55.
On dev36, our test of negotiating positions, Shimmer scored 93 against
90 for Claude and 94 for GPT. On six of the ten benchmarks, Shimmer reached
at least 75% of the higher cloud score.

We used all ten sets of questions while building Shimmer. The final
evaluation remains sealed.

All scores are out of 100. Higher is better. F1 balances how many relevant
items a system finds with how many of its findings are correct. Macro-F1
gives each answer category equal weight. The question count is for Shimmer.

| Benchmark | What it asks | Questions | Score type | Trained Qwen alone | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol | Simple rule v Shimmer |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| Corr2Cause | Does a causal claim follow from the stated correlations? | 125 | F1 | 0 | **91** | 71 | 55 | 108 v 110 of 125 |
| dev36 (ours) | What position does each party take in a negotiation? | 120 | macro-F1 | 53 | **93** | 90 | 94 | 107 v 112 of 120 |
| SciTab | Does a scientific table support a claim? | 33 | macro-F1 | 63 | **81** | 94 | 80 | 18 v 27 of 33 |
| LLM-Deliberation (a) | Which deal satisfies all parties? | 60 | Success rate | 42 | **87** | 79 | 100 | 60 v 52 of 60 |
| CaSiNo (a) | Which split is best for one side and still acceptable to the other? | 24 | Success rate | 4 | **75** | 92 | 67 | 18 v 18 of 24 |
| SEM-TAB-FACTS (b) | Does a table support a statement? | 88 | F1 | 30 | **77** | 98 | 83 | 37 v 68 of 88 |
| ContraDoc (e) | Does a document contradict itself? | 11 | F1 | 60 | **60** | 83 | 50 | 71 v 60 (F1) |
| CLadder | Causal questions with a yes or no answer | 120 | Per cent correct | Not measured | **59** | 96 | 93 | 60 v 71 of 120 |
| UNBench (c) | Will a UN draft resolution be adopted? | 24 | Balanced score | Not measured | **58** | 96 | 96 | 15 v 14 of 24 |
| RedlineBench (d) | Where does a contract need a change? | 48 | Per cent correct | 35 | **35** | 81 | 71 | 37 v 17 of 48 |

The last column counts correct answers, except on ContraDoc, where it shows F1.
The rules use no language model. On dev36 the rule looks for words of objection.
On Corr2Cause (where its F1 is 0), SciTab, SEM-TAB-FACTS, ContraDoc and CLadder it
always gives the same answer.

**(a) LLM-Deliberation and CaSiNo.** We built both tasks using published
data. Shimmer used a calculator. The cloud models did not. With the same
calculator, a simple rule answers all 60 LLM-Deliberation questions
correctly, against 52 for Shimmer. Only Shimmer took this set of 60. The other three scores for
LLM-Deliberation come from an earlier set of 24. On CaSiNo, taking
the first row of the calculator's list scores the same as Shimmer.

**(b) SEM-TAB-FACTS.** Only Shimmer answered these 88 questions. The other
three scores come from an earlier set of 34.

**(c) UNBench.** The cloud models said they remembered most of these votes: Claude 22
of the 24 and GPT 19. With names and dates changed in 23 of the drafts, they still
said they recognised 20 and 19. Their scores may therefore partly measure memory.
Shimmer gets 14 of the 24 right; two simple rules get 14 and 15.

**(d) RedlineBench.** We wrote the questions using the benchmark's
documents. We scored only whether the system found the right place to
make a change, not how it worded the change. Shimmer
finds 17 of the 48. A simple rule, picking the sentence with the most
brackets, finds 37. We found that rule after seeing the answers. A rule
fixed beforehand gets 35.

**(e) ContraDoc.** Shimmer scores 60. Always answering "contradiction"
scores 71.

We merged the separate V1, V2 and V3 trials into one version of Shimmer.
All new measurements use it. The scores for SciTab, SEM-TAB-FACTS,
ContraDoc, CLadder and UNBench predate the merge. We have not yet repeated
those tests on the merged version. The published code does not yet include
all of that version. The desktop product does not automatically run the
configurations measured here.

These results replace the figures from 20 and 21 December.
See [earlier results](docs/RESULTS.md) and [evaluation lessons](docs/LESSONS.md).

### Earlier negotiation evaluation, 3 December 2026

On 40 synthetic negotiation items, quote-checked Shimmer scored 0.462
for advice that matched the next round, compared with 0.404 for the model
alone and 0.532 for the cloud reference. For predicting which points would
remain open, Shimmer scored 0.322, the model alone 0.332 and the cloud
reference 0.518. Predicting the next round tells us little about whether
a party should accept a proposal.

## Roadmap

Current work focuses on RedlineBench, CLadder and UNBench.
Follow progress in [issue #390](https://github.com/seckinozbek1/project-shimmer-deployment/issues/390).
The [evaluation plan](docs/EVALUATION_PLAN.md) describes how we search
for and tune configurations.

| Stage | Intended outcome |
| --- | --- |
| **Beta** | One reviewer can set up a review, inspect evidence and export the result in a single workspace. Developers can integrate Shimmer through a documented API and an installable Python package. |
| **1.0** | Teams can deploy Shimmer for multiple users with managed access, role permissions and privacy and masking policies tailored to their environment. |

The [installable Python client](python_client/README.md) reads run status,
findings and exports from an existing authenticated server.

## Documentation

- [Operator guide](docs/USER_GUIDE.md) and [runtime settings and API routes](docs/RUNTIME_REFERENCE.md)
- [Review method](docs/METHOD.md) and [known limitations](docs/LIMITATIONS.md)
- [Training input checks](tools/runpod_jobs/roles_train_checks.py) for provenance, exclusions and held-out data separation
- [Version](VERSION), [changelog](CHANGELOG.md), [citation](CITATION.cff) and [MIT licence](LICENSE)
