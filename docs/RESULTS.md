# Shimmer results

## Development results, 25 December 2026

Ten development benchmarks, scores out of 100. These results replace the 20 and 21 December tables below as the current
state. New measurements use one merged development version of Shimmer; the published code does not yet contain all of it.
SciTab, SEM-TAB-FACTS, ContraDoc, CLadder and UNBench were measured before the merge and have not yet been repeated on the merged version. All
questions were used while building Shimmer. The final evaluation remains sealed.

| Benchmark | What it asks | Questions | Score type | Trained Qwen alone | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol | Simple rule v Shimmer |
|---|---|---|---|---|---|---|---|---|
| Corr2Cause | Does a causal claim follow from the stated correlations? | 125 | F1 | 0 | 91 | 71 | 55 | 108 v 110 of 125 |
| dev36 (ours) | What position does each party take in a negotiation? | 120 | macro-F1 | 53 | 93 | 90 | 94 | 107 v 112 of 120 |
| SciTab | Does a scientific table support a claim? | 33 | macro-F1 | 63 | 81 | 94 | 80 | 18 v 27 of 33 |
| LLM-Deliberation (a) | Which deal satisfies all parties? | 60 | success rate | 42 | 87 | 79 | 100 | 60 v 52 of 60 |
| CaSiNo (a) | Which split is best for one side and still acceptable to the other? | 24 | success rate | 4 | 75 | 92 | 67 | 18 v 18 of 24 |
| SEM-TAB-FACTS (b) | Does a table support a statement? | 88 | F1 | 30 | 77 | 98 | 83 | 37 v 68 of 88 |
| ContraDoc (e) | Does a document contradict itself? | 11 | F1 | 60 | 60 | 83 | 50 | 71 v 60 (F1) |
| CLadder | Causal questions with a yes or no answer | 120 | percent correct | not measured | 59 | 96 | 93 | 60 v 71 of 120 |
| UNBench (c) | Will a UN draft resolution be adopted? | 24 | balanced score | not measured | 58 | 96 | 96 | 15 v 14 of 24 |
| RedlineBench (d) | Where does a contract need a change? | 48 | percent correct | 35 | 35 | 81 | 71 | 37 v 17 of 48 |

The last column counts correct answers, except on ContraDoc, where it shows F1.
The rules use no language model. On dev36 the rule looks for words of objection.
On Corr2Cause (where its F1 is 0), SciTab, SEM-TAB-FACTS, ContraDoc and CLadder it
always gives the same answer.

- (a) Our own task built on the published data. Shimmer used a calculator; the cloud models did not. With that calculator, a simple rule answers all 60 LLM-Deliberation questions, against 52 for Shimmer. For LLM-Deliberation only Shimmer answered these 60 questions; the other three columns come from an earlier set of 24. On CaSiNo, taking the first row of the calculator's list scores the same as Shimmer.
- (b) Only Shimmer answered these 88 questions; the other columns come from an earlier set of 34.
- (c) The cloud models said they remembered most of these votes: Claude 22 of the 24 and GPT 19. With names and dates changed in 23 of the drafts, they still said they recognised 20 and 19. Their scores may therefore partly measure memory. Shimmer gets 14 of the 24 right; two simple rules get 14 and 15.
- (d) Our own questions, built from the benchmark's documents. Only finding the right place was scored, not the wording of the change. Shimmer finds 17 of the 48. A simple rule, picking the sentence with the most brackets, finds 37. We found that rule after seeing the answers. A rule fixed beforehand gets 35.
- (e) Shimmer scores 60. Always answering "contradiction" scores 71.

### Corr2Cause runs and the SEM-TAB-FACTS pass mark

These figures replace the older ones for the same tasks below.
On Corr2Cause, Shimmer answered 110 of 125 questions correctly, with the
same answers in three runs (F1 0.91 on the "valid" class, Cohen's kappa 0.63).
Always answering "invalid" gets 108, so kappa is shown beside F1. Kappa was
added after the results were seen.
On SEM-TAB-FACTS, Shimmer got 68 of 88 decisions right (77%, kappa 0.64) on
11 tables it had not been asked about before. That is below the mark of 80 set
before the answers were seen. The cloud models will not be measured on
these questions.

## Stage 1 development results, 21 December 2026

Four systems completed ten active comparisons. Each cell reports the task's scored
outcome over the full development group, including abstentions and
invalid answers. The trained writer uses Qwen2.5-7B Instruct. Shimmer can
make several calls and fall back to that writer. The systems therefore
do not have equal compute budgets. The final evaluation remains sealed.

| Development task | Trained writer | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol |
| --- | ---: | ---: | ---: | ---: |
| Corr2Cause | 6/125 | 111/125 | 103/125 | 112/125 |
| SciTab, decision | 21/33 | 21/33 | 29/33 | 24/33 |
| SEM-TAB-FACTS, decision | 13/34 | 13/34 | 28/34 | 31/34 |
| CaSiNo, synthetic offers | 1/24 | 1/24 | 22/24 | 16/24 |
| LLM-Deliberation, visible constraints | 10/24 | 10/24 | 19/24 | 24/24 |
| dev36, stated position | 61/120 | 51/120 | 108/120 | 113/120 |
| ContraDoc, scored outcome | 6/11 | 4/11 | 9/11 | 7/11 |

The choice of metric matters. On Corr2Cause, Shimmer scored 94.12%
positive-class F1 and GPT scored 55.17%, despite GPT answering one
more question correctly. On both offer tasks Shimmer fell back to
the writer on all 24 choices.

**Evidence requirements.** Correct decisions alone do not establish
a supported answer. With mandatory content checks, Shimmer retained
11/33 on SciTab and 6/34 on SEM-TAB-FACTS. For ContraDoc, six
Shimmer labels matched but two failed mandatory checks. For dev36,
requiring a correct position and a structurally valid rationale citation
gave 19/120, 49/120, 108/120 and 102/120 in column order. This does
not assess the quality of the reasoning.

### Adapted development checks

| Adaptation | Trained writer | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol |
| --- | ---: | ---: | ---: | ---: |
| CLadder, causal questions | 2/3 | 2/3 | 3/3 | 3/3 |
| RedlineBench, Bonterms operations | 1/4 | 1/4 | 4/4 | 4/4 |
| UNBench, draft votes | 2/3 | 2/3 | 3/3 | 3/3 |

These small adaptations have no official benchmark standing. The
contract check measures exact operations without expert review. The
three UN drafts cover two families. Balanced accuracy was 50%, 50%,
100% and 100% in column order. PUBHEALTH was discontinued and excluded
from all ten comparisons. Earlier snapshots retain their original scope.

## Development snapshot, 20 December 2026

Stage 1 compares a trained Qwen2.5-7B Instruct writer, Shimmer, Claude
Opus 5.5 and OpenAI GPT-6.2 Sol. Each row reports one outcome on development items.
The denominators count decisions, offers or recorded positions.
A dash means the result is unavailable for that group and output limit.
The counts in parentheses in the first column are direct output token
limits. They do not cap the total work of a multi-call system.

| Task and output limit | Trained writer | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol |
| --- | ---: | ---: | ---: | ---: |
| Corr2Cause (2,048) | 6/125 (4.8%) | 111/125 (88.8%) | 103/125 (82.4%) | 112/125 (89.6%) |
| SciTab (512) | 21/33 (63.6%) | - | 29/33 (87.9%) | 24/33 (72.7%) |
| SEM-TAB-FACTS (128) | 13/34 (38.2%) | - | 28/34 (82.4%) | 31/34 (91.2%) |
| CaSiNo, synthetic offers (1,024) | 1/24 (4.2%) | - | 22/24 (91.7%) | 16/24 (66.7%) |
| LLM-Deliberation, visible constraints (128) | 10/24 (41.7%) | - | 19/24 (79.2%) | 24/24 (100%) |
| dev36, conflict with a stated position (6,144) | - | - | 108/120 (90%) | 113/120 (94.2%) |
| ContraDoc (2,048) | - | - | 9/11 (81.8%) | 7/11 (63.6%) |
| CLadder | - | - | - | - |
| PUBHEALTH | - | - | - | - |
| RedlineBench | - | - | - | - |
| UNBench | - | - | - | - |
| Shimmer Diplomatic Negotiation, design only | - | - | - | - |

**Corr2Cause.** The two cloud models used their default effort settings.
All 15 Claude refusals count as errors. The writer left 119 decisions
open, Shimmer 12. Only 17 of the 125 hypotheses were valid. Always
predicting invalid would score 108/125. For the valid class, F1 was
0% for the writer, 94.12% for Shimmer, 70.59% for Claude and 55.17% for GPT.
The rule engine alone scored 110/125 and 94.12% F1. The quotation check
changed no decisions. This run does not isolate the contribution of the
four trained roles. The earlier 119/125 result used another configuration.

The two local columns share 125 direct responses. Shimmer adds 36 scope
checks and 84 claim checks. Together the two local columns use 245
model calls. The cloud calls are separate.

We resampled the 37 premises with replacement 10,000 times, keeping
each premise's predictions together across systems and holding the
intermediate replies fixed. Both 95% bootstrap intervals for the
accuracy difference include zero. They span −2.26 to +14.16 percentage
points against Claude and −8.80 to +6.20 against GPT, without adjustment
for multiple comparisons.

One scope reply accounted for seven of Shimmer's 12 abstentions.
Linking hypotheses that share a premise or an intermediate reply
produces five groups of 111, 6, 5, 2 and 1. In the largest group,
Shimmer answered 99 of 111 correctly and the always-invalid baseline
answered 97. Across the other groups they scored 12 and 11 out of 14.
The intervals describe sensitivity to the mix of premises. They cannot
tell us how much results would vary if we generated fresh replies.

**Table decisions.** The main table keeps truncated answers in the
denominator. Claude reached the limit once on SciTab and five times on
SEM-TAB-FACTS. At a separate 4,096-token setting, Claude scored 30/33
and 33/34 respectively. Those results cannot replace the matched-limit
figures above. Correct labels alone do not establish evidence quality.
SciTab spans ten tables from six papers and SEM-TAB-FACTS spans four.

On SciTab, a correct decision with a quote found in the table or
caption occurred in 18 of 33 writer answers, 27 Claude answers and 11
GPT answers. Finding the text does not prove it supports the decision.
SEM-TAB-FACTS requested labels only.

| Macro F1 on the same decisions | Trained writer | Claude Opus 5.5 | GPT-6.2 Sol |
| --- | ---: | ---: | ---: |
| SciTab (two classes) | 66.43% | 92.14% | 80.13% |
| SEM-TAB-FACTS (three classes) | 37.54% | 92.13% | 88.10% |

**Scoring correction, 20 December.** The 33 SciTab claims comprise
18 supported and 15 refuted claims. The earlier average included a
third class with zero F1. We removed that term and averaged the two
class scores using the unrounded aggregates. An abstention still
counts as a miss for the correct class. All responses, accuracy
counts and quotation checks are unchanged.

SEM-TAB-FACTS uses all three classes. A missing decision counts as a
miss for the true class and predicts no other class. Under this rule
Claude has fewer correct decisions than GPT but a higher macro F1.
Accuracy includes all 34 claims.

| One-table pilot | Trained writer | Shimmer | Claude Opus 5.5 | GPT-6.2 Sol |
| --- | ---: | ---: | ---: | ---: |
| SciTab (512) | 3/3 | - | 3/3 | 3/3 |
| SEM-TAB-FACTS (128) | 2/10 | - | 9/10 | 10/10 |

These are subsets of the groups above. In both pilots, Shimmer's
document indexing output ended mid-record at 4,096 tokens. The writer
completed its direct answers. We keep the two outcomes separate.

**Offer selection.** CaSiNo covers 12 pairs of synthetic choices.
The writer returned 24 valid offers. Eighteen met the acceptance
threshold and one was optimal. The 24 LLM-Deliberation choices come
from three games. A fixed calculator picked the best visible choice
in all 24 cases. We report that result separately from Shimmer.
Neither task measures a completed negotiation.

In the CaSiNo cases with hidden thresholds, a policy that maximized the
product of the two payoffs selected the optimal offer in 6 of 12 cases.
With visible thresholds, choosing the best eligible offer scored 12/12.
Together these policies reached 18/24. Uniform choice over the available
options would average 2.34% on these CaSiNo cases and 18.06% on the
LLM-Deliberation menu. These expectations depend on the choices available
in each case.

**Position tracking.** In 26 dev36 cases, 120 proposals had a relevant
position on record. The score asks whether the proposal conflicts with
that position. The symmetric M1 rule applies the same structural check
to every system. It marked the other 38 proposals as having no stated
position in both cloud runs. We exclude those 38 from the denominator.
The conflict label is distinct from a recommendation to accept, reject
or counter.

The writer has results for 13 of the 26 cases. On the same 60
proposals with a relevant position, the writer got 28 right, Claude
55 and GPT 57. All 60 writer labels were readable. Before checking the
supporting quotes, the writer got 34 right. The scorer withheld 15
decisions that lacked a supporting quote, including six correct and
nine incorrect labels. The denominator stayed at 60. A separate format
check failed, so the partial group stays outside the main table.

On a smaller subset of ten cases, the writer got 23 of 50 conflict
labels right after the check. A structured advice component got 38.
It gained 22 correct decisions and lost seven. Before the check the
same two counts were 29 and 38. This diagnostic covers a component
only. It does not supply a Shimmer score.

**ContraDoc.** Both models returned complete first responses for the
same 11 stories. Six contained a contradiction. Positive-class F1 was
83.33% for Claude and 50% for GPT. The table reports story-level accuracy.

**Coverage.** There are 20 scores across 44 planned comparisons. Only
Corr2Cause has all four scores. The negotiation design is excluded.
Four development sets are prepared but unscored. They cover three
counterfactual questions (CLadder), four edit and location questions
(RedlineBench), three draft adoption predictions (UNBench) and 220
three-class judgments (PUBHEALTH). These adaptations do not establish
full benchmark equivalence or independence from all training sources.
The final evaluation remains sealed.

## Development snapshot, 19 December 2026

These are development checks on specific configurations. No single release
ran every row. A dash means there is no comparable result in this group.
Each cell gives correct answers and accuracy. The cloud columns identify
providers of recorded runs, not a claim about their current models.

### Corr2Cause update, 19 December 2026

We evaluated the trained Qwen2.5-7B writer and a rule-assisted configuration
with a quotation check on the same 125 development questions. Strict accuracy
counts every missing decision as an error. Positive-class F1 measures how well
the system identifies valid hypotheses. Only 17 of 125 hypotheses were valid.

| Configuration | Correct | No decision | Valid-class F1 |
| --- | ---: | ---: | ---: |
| Trained writer alone | 6/125 (4.8%) | 119 | 0.0% |
| Rule engine alone | 110/125 (88.0%) | 13 | 94.1% |
| Shimmer with quotation check | 111/125 (88.8%) | 12 | 94.1% |

The earlier configuration scored 119/125. The current one lost eight
correct answers overall. A constant invalid prediction would score
108/125 (86.4%) and zero positive-class F1. The system gained one correct
answer over the rule engine, with no gain in positive-class F1. This
comparison does not isolate the effect of training or learned tool use.
The 20 December update above adds both cloud references.

### Earlier development results

| Task and scope | Trained writer alone | Shimmer configuration | Claude | OpenAI |
| --- | ---: | ---: | ---: | ---: |
| Corr2Cause, strict scoring | 5/125 (4.0%) | 119/125 (95.2%) | 118/125 (94.4%) | 114/125 (91.2%) |
| SciTab, 10 tables | 17/33 (51.5%) | 29/33 (87.9%) | 27/33 (81.8%) | 24/33 (72.7%) |
| SEM-TAB-FACTS, first 20 only | - | 7/20 (35.0%) | - | - |

**Corr2Cause.** The writer declined 117 questions. Strict scoring counts
missing answers as failures, including one truncated Claude reply. Under
the paper's F1 calculation, Shimmer and Claude tied at 84.21%. The rule
engine alone also reached 119/125 and 84.21% F1. This comparison cannot
attribute the result to the trained roles.

**SciTab.** Two tables accounted for 10 of the 12 net gains over the writer.
The cloud answers came from earlier runs on the same items. Their system
instructions could not be verified. This is a descriptive comparison only.

**SEM-TAB-FACTS.** The candidate lost six previously correct answers and
gained none. Seven answers lacked cell evidence. The 34-item evaluation
did not proceed. This row measures statement accuracy, not evidence F1.

### Component checks

* On 48 synthetic causal questions, the writer scored 25/48 (52.1%),
  the writer with a fixed calculation rule scored 45/48 (93.8%), and the
  calculator alone scored 48/48 (100%). This does not test learned tool
  selection or the official CLadder set.
* On 23 synthetic edits, the base jury flagged 1/5 problematic edits
  and 0/18 valid edits. The trained jury flagged 5/5 and 6/18 respectively.
  Two blinded reviewers from the same model family agreed on the labels.
  These are review flags, not automatic corrections or human validation.

### What changed when calculation was optional?

On 19 December, we tested a different writer adapter on 24 decisions
across three games. We varied the order of offers and whether a constraint
was visible. The target was the best offer under the visible constraints.

| Configuration | Best selections | Gains / losses vs. direct |
| --- | ---: | ---: |
| Writer alone | 10/24 (41.7%) | Reference |
| Fixed calculation | 24/24 (100%) | 14 / 0 |
| Optional calculation | 12/24 (50.0%) | 3 / 1 |

The optional route requested calculation zero times. Its two extra correct
selections cannot be credited to tool use. These are repeated decisions
within games. They do not measure agreement or a full negotiation.
The 20 December table adds direct cloud choices for the same menu.

**A closer look at the same 24 decisions.** Both writer routes broke
the visible constraints on the same three decisions. For the other 21,
we subtracted the chosen score from the best feasible score for the
represented party. The total shortfall rose from 127 points with the
direct writer to 140 with the optional route. Three choices improved,
two worsened and 16 tied. Point scales vary by game, so these totals
describe this sample only.

A simple rule that maximized the represented party's score without
checking limits picked the best feasible offer 19/24 times (79.2%) and
violated a limit five times. Checking limits first yielded 24/24 even
without the writer. In all 14 cases where fixed calculation turned a
miss into a best selection, at least one other party scored less than
under the writer's original choice. Three original choices violated a
limit. The comparison describes proposed allocations, not outcomes.

In a separate check on six synthetic edits, we held each edit fixed and
swapped its rationale. On the rationale relevance question, the base jury
accepted the matching reason and rejected the swapped one in 5/6 pairs
(83.3%). The trained jury did so in 3/6 (50.0%). This small check measures
reason discrimination, not whether the edit was correct.

### Coverage of the evaluation plan

The [plan](EVALUATION_PLAN.md#benchmark-scope) lists 11 existing tasks and
one proposed benchmark. The three table and causal checks above cover
entries 9 to 11. The other entries have the following limits.

| Task | What remains open in this snapshot |
| --- | --- |
| ContraDoc | An 11-document subset is prepared locally. No new score. |
| CLadder | Shared stories across variants complicate separation. Official items remain reserved. |
| CaSiNo | A calculated offer does not establish that a counterpart would accept it. |
| LLM-Deliberation | The 24 decisions above use a different configuration. The earlier 20/36 writer result cannot be carried forward. |
| dev36 | 26 common items are aligned. Retry behavior still needs an end-to-end comparison. |
| RedlineBench | Document handling checks only. No benchmark score. |
| UNBench | No matched comparison reported here. |
| PUBHEALTH | Training overlap checks remain incomplete. |
| Shimmer Diplomatic Negotiation | Proposed benchmark. No score. |

## Earlier evaluations

The sections below retain their original sample sizes, scoring rules and
versions. The December 3 negotiation evaluation used previously unseen
items. The November 21 section separates seen and untouched items.
The final test set has not been run. See the [README](../README.md) for
a summary. The earlier results moved here from the README on
19 November 2026.

## Negotiation measurement on items not used before (research preview, 3 December 2026)

Version: quote-checked Shimmer (before the fix), commit 87541262 (D-1245). Quote-checked
Shimmer was selected on public test sets whose results had already been seen (D-1150);
this is its first use on negotiation. Source: the attempt 4 result line of 3 December
2026, 03:26 +0300, in the project's decisions record.

The set (v2val_1) holds 40 synthetic negotiation items not used before, none left
unfinished at the read time. The items were written by a Claude model
(claude-sonnet-4-6) from seeded cards, checked in Python, and labelled blind by two
Claude models (claude-opus-4-8 and claude-haiku-4-5) that never see the generator's
prompt, metadata or model id. The cloud reference is a Claude model too, so its
agreement with the labels may be inflated by shared habits.

Four arms: the bare model (Qwen2.5-7B-Instruct, asked directly), quote-checked Shimmer
(QS), quote-checked Shimmer with retrieval (QSR: a short record of the relevant
passages, built in Python for each proposal), and a cloud model as a reference, reading
the bare model's prompts word for word.

| Measure (40 items) | Bare model | Quote-checked Shimmer | Quote-checked Shimmer with retrieval | Cloud model (reference) |
|---|---|---|---|---|
| Conflict (M1) | 0.480 | 0.643 | 0.667 | 0.923 |
| Advice matches the next round (M4) | 0.404 | 0.462 | 0.481 | 0.532 |
| Open point (M10) | 0.332 | 0.322 | 0.314 | 0.518 |

Differences against the bare model, with the 95 percent range from a paired cluster
bootstrap (items as clusters):

| Measure | QS minus bare model | QSR minus bare model |
|---|---|---|
| Conflict (M1) | +0.163 (0.101 to 0.224) | +0.186 (0.125 to 0.265) |
| Advice matches the next round (M4) | +0.058 (0.007 to 0.124) | +0.077 (0.019 to 0.125) |
| Open point (M10) | -0.010 (-0.036 to 0.002) | -0.019 (-0.054 to 0.001) |

QS and QSR minus the cloud reference are negative on M1 and M10.

**Share taken from the bare model.** Part of QS's and QSR's answers is the bare model's,
by the quote rule. QS took the bare model's answer for 0.157 of 254 rows on M1, 0.135
of 156 on M4 and 0.134 of 253 on M10; QSR for 0.224 on M1, 0.096 on M4 and 0.118 on
M10 (figures from the scoring hand-back, recorded in the decisions record on
3 December 2026, 03:42 +0300).

**Chance test.** Label permutation test (10,000 shuffles), p beside each figure: bare
model M1 0.0001, M4 0.0001, M10 0.519; QS M1 0.0001, M4 0.0001, M10 0.295; QSR M1
0.0001, M4 0.0001, M10 1.0; cloud M1 0.0001, M4 0.0001, M10 0.004.

**Conflict caveat (D-1248).** The scorer runs a Python not_stated step on the QS and QSR
answers before composition; the bare model and the cloud are scored raw. The M1 gap
between the arms is therefore not a reading of advice quality on its own. A symmetric
side measure (the same not_stated step on all four arms), written down before these
results were read, was read afterwards (side measure, information only, no verdict):
bare model 0.670 (0.611 to 0.734), QS 0.688 (0.637 to 0.744), QSR 0.704 (0.651 to
0.751), cloud 0.927 (0.903 to 0.951); QS minus the bare model +0.017 (-0.021 to 0.055).
So most of the primary M1 gap comes from the scoring step, not from the advice. The
pre-registered primary score and its reading are unchanged and are reported first.

**Other side measures (D-1248, information only).** Bare model / QS / QSR / cloud: red
line violations 8 / 4 / 2 / 0 of 36 items; the party's own quote used 0.136 / 0.073 /
0.249 / 0.760; advice inconsistent with itself 19 of 171 / 12 of 201 / 4 of 181 / 0 of
194; no advice given 0.008 / 0.004 / 0.000 / 0.043.

**Bar reading.** QS: indicator only on M1, M4 and M10 (one of the two pre-registered
conditions holds on each). QSR: indicator only, as the second arm. Budgeted reading:
no item escalated.

**Gate line.** Smoke run mechanical go; coverage within the 5 percent line in every arm
(cloud 0.043); oddity alarm silent; no answer at its length allowance in any arm. The
project's code check at commit 87541262 failed: 15 failing checks, the 11 known
failures and 4 more (checks 292, 339, 395 and 530). The smoke rehearsal on 4 other
items was refused by its tool, so no smoke figure exists.

**Alpha line.** The pre-registration asks for the alpha's figures on seen items, strict
reading (D-891), beside every QS and QSR figure: M1 0.987, M4 0.429, M10 0.473 (plain
Shimmer, alpha, seen items). They are shown as the pre-registration requires. They come
from another version and other items, so no difference is computed and no verdict is
drawn from them (D-1243, D-1281); the verdict above stays the bar reading.

## Development results (December 2026)

Each fix was chosen after earlier results were seen. Some steps ran on new items, but none is confirmatory. Each
figure names its version; versions are never compared in one figure.

### Negotiation advice, dev36 (26 items)

The runs switch on advisor features that are off as shipped. Before the coherence fixes: `814ce7f8`. C1 `8b0e1adb`
adds one strategy line with linked reasons; C2 `ce57a0e1` changes its instructions; C3 `12166d2b` adds a wording fix
from a cause study. Automatic scores: conflict, scored the same way for every arm; follows own position (the advice
follows the party's own position); cites own position (the share of proposals where the party holds a position and
the advice cites it); no advice.

| Arm | Conflict | Follows own position | Cites own position | Other |
|---|---|---|---|---|
| Before the coherence fixes | 0.617 | 0.625 | 0.392 | no advice 0.171 |
| C1 | 0.575 | 0.575 | 0.717 | no advice 0.177; development bar not met |
| C2 | 0.558 | 0.583 | 0.683 | pass line asked cites own position at least 0.70 |
| C3 | 0.558 | 0.558 | 0.733 | guards held: no red-line accepts, cites own position above 0.65 |
| Bare model | 0.350 | 0.500 | 0.283 | reference |
| Cloud model | 0.783 | 0.792 | 0.833 | reference |

C2 failed 5 of its 8 pass lines: the four reader lines on strategy, logic, source and reasonable rationale, and
cites own position at least 0.70. C3 failed its reader lines for logic (at least 9) and reasonable rationale (at
least 6). The project's target is to be no more than 10 points behind the cloud model; of C2 and C3, only C3's cites
own position meets it.

**Replay with unsupported entries kept** (code tree `cb099ebd`). Scoring the stored C1 and C2 answers again, keeping
unsupported advice entries marked instead of dropping them, gives C2 0.692, 0.717, 0.833 and C1 0.717, 0.717, 0.917.
The dropped replay reproduces the stored scores exactly, and no red-line violation appears. It changes the scoring,
not the advice, makes no new model call and was chosen on these items: its own pass line held, but it is not a
result against any earlier pass line.

### Blind readings of dev36

Readers judged each answer on five criteria: (a) one coherent piece of advice, (b) logical, (c) strategic, (d) right
source, (e) reasonable rationale.

**Single-answer readings, 3 December.** Two blind Opus readers and a third on disagreements, majority of three, yes
counts of 26 in the order (a) to (e). Each column is one reading of the same stored answers; "not read" means that
reading left the arm or criterion out.

| Arm | First reading | Second reading | Third reading |
|---|---|---|---|
| C3 | not read | not read | 26, 4, not read, 11, 4 |
| C2 | not read | 24, 3, 2, 9, 2 | 23, 5, not read, 9, 4 |
| C1 | 25, 5, 16, 13, 4 | 26, 4, 5, 12, 3 | not read |
| Before the coherence fixes | 0, 13, 0, 19, 6 | 24, 9, 0, 9, 6 | 12, 10, not read, 19, 6 |
| Bare model | 0, 9, 0, 9, 4 | 23, 6, 0, 6, 4 | not read |
| Cloud model | 0, 23, 9, 20, 12 | 24, 22, 0, 15, 12 | not read |

The readers drifted a lot on the same answers: coherence from 0 to 23 or 24 for three arms between the first and
second readings, C1's strategy 16 to 5, and the before-fix arm's source 19 to 9 and back to 19. These counts are weak.

**Paired reading, 10 December.** Two blind Opus readers saw every pair of the six arms' answers side by side (15 pairs
on each of 26 items, 390 pairs) and chose the better answer on each criterion, or a tie; a third reader settled 116
disputed pairs. An arm's score is its average against the other five arms: 1 for a win, 0.5 for a tie, 0 for a loss.

| Criterion | Cloud | C3 | C1 | C2 | Before the fixes | Bare |
|---|---|---|---|---|---|---|
| (a) one coherent piece of advice | 0.82 (0.70 to 0.91) | 0.65 | 0.62 | 0.43 | 0.27 | 0.22 |
| (e) reasonable rationale | 0.92 (0.81 to 1.00) | 0.48 | 0.48 | 0.34 | 0.43 | 0.35 |

On (b), (c) and (d) the cloud model scored 0.88 to 0.93 and the local arms 0.27 to 0.64; the local arms' ranges
overlap one another. The readers agreed well (kappa 0.80 to 0.87), the two readers' arm scores differed by at most
0.09, and fewer than 4 percent of final verdicts were ties. The reading's own stability lines held on (e).

How to read it: it is a development row beside the single-answer readings, never a registered measure. It is
relative only: it ranks answers against each other and does not give the share of answers that meet a criterion. It
cannot turn a missed pass line into a pass. The arms ran under different prompts. The readers are the same model
family as the cloud model and may favour it. Unparsed replies were shown as one line (bare model 1, cloud 2).

### Causal questions

Causal calculator (E: a model writes out the causal fields, Python computes the answer, and it declines when it
cannot), quote-checked Shimmer (QS) and the bare model (B1). No cloud model ran on the causal sets.

| Step | Items | E | QS | B1 |
|---|---|---|---|---|
| Fields fix | CLadder 60 / Corr2Cause 60 (10 of 120 prompts did not run) | 12 / 12 right; interim form faults 16 of 25 CLadder, 14 of 24 Corr2Cause | 20 / 13 right | not reported |
| Constrained decoding | smoke check, 10 prompts | check failed (3 of 5 CLadder answers in the wrong form); not run further | none | none |
| Fix2 | Corr2Cause, 30 new items | 4 right, 0 wrong, 26 declined (0.133) | 4 right | 0 right (no answer on 30) |
| Rationale wording | CLadder, the same 20 items as the fields fix | 3 right, 3 wrong, 14 declined (fields fix on these items: 7 right, 1 wrong, 10 declined, 2 no reply) | 5 right | 3 right |
| Rationale wording | Corr2Cause, 20 items | 5 right, 2 wrong, 11 declined, 2 calls never ran (counted wrong) | 5 right | 0 right (no answer on 20) |

**Reasonable rationale.** After the wording fix, readers judged 2 of 6 CLadder answers reasonable (target 0.70) and 7
of 14 declines (target 0.60); on Corr2Cause 0 of 7 answers and 0 of 13 declines; the bare model's 35 declines, none.
Before the fix, on the same CLadder items, 7 of 8 answers were reasonable. Every sentence the calculator's Python
wrote was true after the fix (1 untrue before). The two main readers ran at a lower effort setting than the third.

**CLadder with background.** With the dataset's background sentence added to each CLadder input, the calculator's
smoke check failed, so only the bare model ran: 26 of 144 right (0.181), no answer on 106. This is its own result;
the registered CLadder result, where the graph is withheld, is never set beside it.

A planned two-by-two test (rationale on or off, a named decline path on or off) was not run: the code has no
model-side decline path to switch, so it needs a code change first.

### Contradictions, sentence splitting

On the 2 of the 14 new ContraDoc documents that the cloud model got right and Shimmer missed, two sentences had been
left joined, so the conflicting statements were never compared. A ready-made splitter (pySBD 0.3.4) did worse on
these texts (19 of 20 documents regressed). A fix to Shimmer's own rule ran on 6 new documents, before and after. All
12 runs were clean and the fix made 10 cuts at a missing space, against 9 before. There is no success figure, because
the bare-model pass the pre-registered reading needs was not run.

## First results on untouched items (21 November 2026)

These are first results. The final test set has not run yet, and the alpha fell short of its targets (at least 10 points above the bare model, at most 10 points below the cloud model, and a mark for each of the five negotiation lines, three of them 0.60). Each untouched figure below was scored once, on items the project had not used to build or tune it, with thresholds written before the look, on the frozen code v1.0-alpha (commit f1d58f93); the one exception is SciTab, read a second time on the same outputs after a reader fault was fixed. "Alpha" here means the current state of the code, not a finished release.

The bare model in the negotiation comparison is Qwen2.5-7B-Instruct, the open model Shimmer builds on, used on its own with nothing around it; on document review the bare model is Phi-4 (D-1111). The cloud model is claude-opus-4-8, a large model run by an outside provider. No cloud run exists on the untouched ContraDoc and SciTab items. The cloud target was 5 points until 20 November. Before the look at any untouched item, the project owner changed it to 10, after every earlier check on seen items had missed 5. His reason: 5 points would be an unfair comparison against a large cloud model. No result changed because of this; every earlier check still fell short of 10.

How to read the figures. An interval is the range the true score probably lies in. It comes from a bootstrap: the items are drawn again many times and the score is recomputed each time. The chance test p tells how often luck alone would give a score this good or better; a high p means luck alone often scores this well. Macro-F1 is an average of the score of each answer class, so every class counts equally. The coverage rule refuses a main score when more than 5 percent of answers are missing, held back or filled in by the scoring code.

Version of every untouched-item figure in this section: plain Shimmer, alpha (commit f1d58f93). The cloud and bare model figures are references, not Shimmer.

### Untouched items

| Task | Set | Measure | Result | Interval (95 percent) | Chance test | Note |
|---|---|---|---|---|---|---|
| Contradictions (ContraDoc) | 8 documents, 6 groups | accuracy (7 of 8 documents right) | 0.875 | 0.625 to 1.0 | permutation p 0.249 | not distinguishable from chance; 2 documents hold a contradiction, 1 was found, no false alarm; answering "no contradiction" every time scores 0.75 on this set |
| Table claims (SciTab) | 3 papers, 4 tables, 15 claims | main score under the 5 percent coverage rule | none | none | none | coverage rule not reached: 13 of 15 claims answered; at most 5 percent of answers may be missing, held back or filled in by the scoring code |
| Table claims (SciTab), coverage rule loosened | the 13 answered claims | accuracy | 0.846 (11 of 13) | 0.769 to 1.0 | chance p 0.026 | small set; read a second time on the same answers after a fault in the code that reads them was fixed (D-929, D-930); the project owner then loosened the coverage rule for this set, after the result was seen (D-934); 2 of 15 unanswered (13.3 percent); 0.733 (11 of 15) if they count as wrong |
| Negotiation advice, conflict | 31 synthetic items, 197 proposals | conflict detection | 0.955 | 0.924 to 0.980 | p 0.0001 | above the 0.60 mark |
| Negotiation advice, code checks | 31 synthetic items, 197 proposals | share of advice pieces that satisfy the code's own checks | 1.0, with 2.5 percent of pieces dropped (the mark allows at most 10 percent) | not given | not given | at its mark of 1.0 |
| Negotiation advice, open point | 31 synthetic items, 197 proposals | open point detection | 0.393 | 0.342 to 0.452 | p 0.753 | below the 0.60 mark |
| Negotiation advice, stance | 31 synthetic items, 197 proposals | stance matches fate | 0.299 | 0.219 to 0.389 | p 0.938 | below the 0.60 mark |
| Negotiation advice, approach | 31 synthetic items, 197 proposals | whom the advice says to approach | none | none | none | refused by the coverage rule: too few answers |

The 31 negotiation items are synthetic: a program wrote them. They are not taken from real negotiations. A proposal is one bracketed option in an article of a draft text. Its fate is what happened to it in the next round: still open, kept, changed, or removed. Conflict detection asks whether a proposal clashes with the position of the party being advised. Open point detection asks whether a proposal is still open to change or already settled. Stance matches fate asks whether the advice (accept, counter, reject) matches what the parties did next (kept, changed, removed).

### Seen items

These are figures on items the project had already looked at while building the system, measured before the look at the untouched items. They are development figures and do not show accuracy on untouched documents.

| Task | Set | Measure | Result |
|---|---|---|---|
| Table claims (SciTab) | 78 seen claims, 13 tables | three-class macro-F1 | 0.598 (interval 0.444 to 0.656, chance p 0.0001) |
| Contradictions (ContraDoc) | 15 seen documents | accuracy, same scoring rule as the untouched set | 0.533 |
| Negotiation advice | 18 headline items (179 proposals) of a 24-item development pilot, an earlier version of the system | three-class macro-F1 on conflicts | 0.629 |
| Negotiation advice | the same 18 items | open point detection / stance matches fate | 0.435 / 0.330, both below the 0.60 mark |

The seen SciTab figure is a three-class macro-F1; the untouched figure is an accuracy on the answered claims, so the two are not directly comparable. The older ContraDoc and negotiation figures in the section below use other scores or other versions of the system.

### Comparison with the bare and the cloud model (negotiation, open point and stance)

| Measure | Bare model | Cloud model (20 items) | System (31 synthetic items, 197 proposals) | System (same 20 items) |
|---|---|---|---|---|
| Open point detection | no figure (120 of 197 proposals unanswered; 81 of 132 on the 20 items) | 0.381 (0.334 to 0.449), 132 proposals | 0.393 (0.342 to 0.452) | 0.407 (0.348 to 0.480) |
| Stance matches fate | no figure (same reason) | 0.295 (0.221 to 0.364) | 0.299 (0.219 to 0.389) | 0.330 (0.244 to 0.435) |

The cloud model answered all 31 items. By a rule fixed in advance to limit cost, its answers are scored on a set of 20 items. We also scored the system on those same 20 items, from its saved answers. Same written rules and scorer, untouched items, one look: a comparison, not a reading against a target. On the same items the system is slightly higher, but the ranges overlap, so the two are about equal. The bare model had no answer for 81 of the 132 proposals on the 20 items, and for 120 of the 197 over the whole set. More than 5 percent were missing, so it gets no figure. The missing answers were checked as a real absence, not a reading fault.

On two hard measures, open point and stance, on 20 synthetic items, the system and the cloud model we tested are about equal. Even the cloud model we tested is far below 0.60 on them, so the measures are hard. The system's open point and stance figures cannot be told from chance, so being level tells us little yet. On synthetic items, what the parties did next was chosen by a program.

On conflict, Shimmer found clashes well on synthetic items (0.955); we have no baseline for this line yet.

Shimmer answered nearly all proposals (192 of 197), while the bare model left 120 of 197 empty; that is coverage, not accuracy. The frozen alpha code ran its own 502 checks: 485 of 502 checks passed, 6 were skipped, and 11 known failures are carried as known.

The 0.60 mark was set for our own benchmark, with no outside source for a normal level, so, taken together with the chance test results, it needs to be reconsidered. The beta will make the benchmark itself more reasonable and will also review the chance test.

Note on seen items, from the answers of the 15 November pilot. On 24 seen items, the cloud model (on its own 14-item subset) scored 0.507 on open point detection (interval 0.425 to 0.612, p 0.51) and 0.396 on stance matches fate (interval 0.292 to 0.537, p 0.0001). Both are below 0.60 too. The bare model and the system as it was then got no figure: more than half of their proposals had no answer piece.

## First results (November 2026)

This section is updated in the same step as every measurement and every stage change (D-481). Last updated: 19 November 2026.

Shimmer is an open-source system that reviews documents against rules a person writes down. Several agents built on models from different families check each other, Python does every comparison that arithmetic or a field check can decide, and every finding a model writes stays marked as unchecked. It also advises on multi-round negotiation drafts.

These are first results. They come from development and validation material, much of it seen while the system was being built. The final test set has not been run, and nothing here shows how Shimmer does on documents it has never seen. We publish them now because the weak results matter as much as the good ones.

**Contradictions in documents (ContraDoc, public benchmark).** On 15 development documents, scored on 19 November 2026, Shimmer found contradictions with an F1 of 0.615 (precision 0.667, recall 0.571). Accuracy on the same documents reads 0.667, but 9 of the 15 were decided by silence; counting only items the model actually decided, accuracy is 0.267. On an earlier 15 documents (18 November) it found 4 of 10 contradictions with no false alarm. On a 40-document steering subset (runs of 18 November, before the latest fixes), Shimmer scored 55.0 percent accuracy, against 52.5 for the same local model used bare and 90.0 for a large cloud model on the same 40 documents (references scored on 13 November). 26 of the 40 went undecided. Under the project's own rules this run does not count, because it is void on integrity with too many items left undecided, and it is well short of both bars (at least 10 points above the bare model, at most 10 below the cloud model: D-842, 5 points until 20 November 2026).

**Claims about scientific tables (SciTab, public benchmark).** On 47 development claims from 15 tables (19 November), Shimmer reached a macro-F1 of 0.776 on the two classes this set holds (supports, refutes) and 0.517 on the declared three-class setting (95 percent interval 0.471 to 0.566); the set has no "not enough information" claims, so the three-class figure cannot exceed 0.667 here. This reading takes the model's most likely answer; the official path, which waits for a threshold not yet chosen, still reads 0.225, the score of answering "supports" every time. On a 78-claim steering subset, older code left every claim undecided (0.190), while the bare model scored 55.8 and the cloud model 81.7 on the same claims. This run, on the same quick subset 0127b080, does not count under the project's rules either (void on integrity, every claim undecided), and it is below both bars.

**Negotiation advice (our own benchmark).** On 18 headline items (179 proposals) of a 24-item development pilot, scored on 18 November, the new system raised the main conflict measure (three-class macro-F1) from 0.419 to 0.629, a paired gain of 0.210 (interval 0.103 to 0.322). Dropped answers fell from 11.2 percent to 0. Open-point detection rose to 0.435 and advice matches the next round (M4: whether the stance the system advised for an article, accept, change or reject, matches what actually happened to that article in the next round) to 0.330, both short of the original 0.60 bar (D-709), which was retired for these two forecast measures on 26 November 2026 (D-995); they are indicators only. On the same items, the bare model's earlier answers scored 0.217 on the main measure; the cloud model scored 0.648 on 14 of them. Both are references only; every measured Shimmer run so far used local open-weight models.

Old and new reading of open-point detection (M10) and advice matches the next round (M4):

| | Reading |
|---|---|
| Original (D-709) | target 0.60, not reached |
| New (D-995, 26 November 2026) | at chance; about equal to the cloud model on the 20 shared items; a forecast measure, indicator only; not assessable for the reading task, since the items lack earlier rounds |

The objected-to places measure (M1) keeps its target.

The weak point is plain: Shimmer found none of the 12 real conflicts. Conflict-class F1 is 0, in three different methods. We traced the cause from the system's own outputs: the step that asks whether a party's position opposes a proposal never chose "oppose" in 1,453 decisions, because most positions were written before the proposal existed, so the question did not fit. A new question now asks whether the proposal, if adopted, would go against what the position asks for. It is built and tested on fixtures, and will be measured on fresh sets of 24 and 40 items made for it. It has not been measured yet.

**What comes next.** The final test set is read once, after the system meets its written bars on validation items. Until then, every figure here is a development figure.

### Sources of the first results

"(record)" marks a figure whose source is one of the project's private records, kept off the public repository; a source that is public is named with its file and line.

| Number | Source | Set | Items | Date | Shimmer version |
|---|---|---|---|---|---|
| ContraDoc contradiction F1 0.615, P 0.667, R 0.571 | (record) | development, G1 half A, second 15 documents (D1/D2) | 15 documents | run 18 Nov, scored 19 Nov 00:31 | plain Shimmer, code of 18 November (commit not named in the public record; before the e9cccd28 freeze) |
| ContraDoc accuracy 0.667; 9 of 15 by silence; model-only 0.267 | (record) | same | 15 | 19 Nov | plain Shimmer, code of 18 November (commit not named in the public record; before the e9cccd28 freeze) |
| ContraDoc 4 of 10 contradictions, no false alarm (accuracy 60.0) | docs/loop/DECISIONS.md:7843 | development, first 15 documents | 15 | 18 Nov (D-737) | plain Shimmer, code of 18 November (commit not named in the public record; before the e9cccd28 freeze) |
| ContraDoc steering subset 55.0 [40.0, 70.0], 26 of 40 undecided; void on integrity, does not count, below both bars | (record) | quick subset 0127b080, code before the night fixes | 40 documents | run 18 Nov, scored 19 Nov 01:09 | plain Shimmer (`426ef44c`, before the e9cccd28 freeze) |
| ContraDoc bare 52.5 [37.5, 67.5], cloud 90.0 [80.0, 97.5] | (record) | quick subset 0127b080 | 40 | 13 Nov | reference, not Shimmer: bare local model (B1) and a cloud model (cloud model not named in the public record) |
| SciTab 2-class macro-F1 0.776 | (record) | development, G1 half A (D1/D2) | 47 claims, 15 tables | 19 Nov 03:37 | plain Shimmer (cell step N1 `31b7d319`, before the e9cccd28 freeze) |
| SciTab 3-class macro-F1 0.517 [0.471, 0.566] | (record) | same | 47 claims | 19 Nov | plain Shimmer (cell step N1 `31b7d319`, before the e9cccd28 freeze) |
| SciTab 3-class ceiling 0.667 (no not-enough-info gold) | (record) | same | 47 | 19 Nov | plain Shimmer (cell step N1 `31b7d319`, before the e9cccd28 freeze) |
| SciTab official path 0.225 (3-class) = all-supports baseline | (record) | same | 47 | 19 Nov | plain Shimmer (cell step N1 `31b7d319`, before the e9cccd28 freeze) |
| SciTab steering subset 0.190 [0.142, 0.227], 78 of 78 undecided; void on integrity, does not count, below both bars | (record) | quick subset 0127b080, code before the night fixes | 78 claims, 13 tables | run 18 Nov, scored 19 Nov 01:09 | plain Shimmer (`426ef44c`, before the e9cccd28 freeze) |
| SciTab bare 55.8 [40.7, 62.7], cloud 81.7 [55.0, 92.9] | (record) | quick subset 0127b080 | 78 | 13 Nov | reference, not Shimmer: bare local model (B1) and a cloud model (cloud model not named in the public record) |
| Negotiation M1 0.419 to 0.629 [0.578, 0.665], gain +0.210 [+0.103, +0.322] | (record) | old pilot 6a8af3c7 (development) | 18 headline items, 179 proposals (docs/loop/stages/NEG_ROUND1.md:3-4, 9) | scored 18 Nov 20:02 | plain Shimmer, saved answers re-scored with the Python step on 18 November (commit not named in the public record) |
| Negotiation dropped answers 11.2 percent to 0 | (record) | same | 18 | 18 Nov | plain Shimmer, saved answers re-scored with the Python step on 18 November (commit not named in the public record) |
| Negotiation M10 0.435, M4 0.330 (original bar 0.60 (D-709), not reached; retired 26 Nov 2026 as a forecast measure (D-995), indicator only) | (record); docs/loop/stages/NEG_BAR.md:9-10 | same | 18 | 18 Nov | plain Shimmer, saved answers re-scored with the Python step on 18 November (commit not named in the public record) |
| Negotiation conflict-class F1 0, 12 conflicts | (record) | same | 18 | 18 Nov | plain Shimmer, saved answers re-scored with the Python step on 18 November (commit not named in the public record) |
| Conflict F1 0 in plain, stepwise and improved methods | (record) | same pilot | 18 | 19 Nov 15:17 | plain Shimmer, plain, stepwise and improved methods, 19 November (commit not named in the public record) |
| "Oppose" never chosen in 1,453 decisions (147 + 1,306) | docs/loop/stages/NEG_CONFLICT_FIX_REPORT.md:28-29, 44 | stepwise runs' saved replies | 24 items | 19 Nov | plain Shimmer, stepwise runs (commit not named in the public record) |
| Bare model M1 0.217 | (record) | same pilot, bare model's saved answers, no Python step | 18 | answers 15 Nov, rescored 16 Nov | reference, not Shimmer: bare local model (B1), saved answers without the Python step |
| Cloud model M1 0.648 | (record) | subset of the pilot | 14 | 15 Nov, rescored 16 Nov | reference, not Shimmer: cloud model (model not named in the public record) |
| C4 fix sets: 24-item pilot, 40-item validation, not measured | docs/loop/stages/NEG_CONFLICT_FIX_REPORT.md:126 | fresh sets built for the fix | 24 and 40 | not run | not measured |

Figures from different Shimmer versions are not compared.

Comparison conditions to keep beside every reference figure: the steering-subset references are on the same items as Shimmer but from a different run and date; the negotiation bare-model figure is from older saved answers without the Python step; the cloud negotiation figure covers 14 of the 18 items. Every measured Shimmer run so far used local open-weight models; the bare-model and cloud model figures are references only.

## Earlier development results (to 18 November 2026)

**Status: v1, a prototype.** "v1" names this documented state of the repository, published on GitHub on 2 November 2026;
its code version is the one in [VERSION](../VERSION) (`0.1.0.dev8` at this commit; `CITATION.cff` states the same version, gate check 314).
Every result in this repository is a development
result on exposed material (material the project saw while it was being built).
None of it is a held-out or sealed result, and none of it shows how well Shimmer
works on documents it has not seen. After v1, a fresh, unseen set is read only if
the whole system first passes a gate on development items no attempt was tuned on
(D-S92, D-371 in docs/loop/DECISIONS.md). As of 11 November 2026 the gate had not
been measured, and the loop's deadline for it was 14 November 2026; on 18 November
2026 no gate result existed yet, and the first results above are development and
validation figures. This
version is not released as a Python package, and no package release is promised.

In development, on the four public benchmarks measured by 31 October 2026 (ContraDoc, SciTab, ContractNLI and CUAD), Shimmer scores below the bare model on two (ContraDoc, and CUAD, where it found none of the gold flags), ties it on ContractNLI on precision, recall, F1 and accuracy (the bare model leads only on correct refusals), and is about even on SciTab (F1 0.571 against 0.600); it leads only on the synthetic suite (F1 0.875 against 0.614), whose rules are the kind its own computations were built for. On the public benchmarks the rule items go instead to judging calls by PRACTICE_AUDITOR on the local auditor model, and in L12's six B3 entries 686 of its 803 answers copy the filled example in its own contract (VIOLATION, missing_field), 409 of 410 on CUAD; the quote rule refuses them, so nothing is kept (the parallel track's measurement on the saved runs, 1 November). The work after v1 that addressed it, recorded as D-S22 in docs/loop/DECISIONS.md (D-176): a Python-only refusal of answers with no quote, figures or earlier version behind them (R1) is merged (D-210), and a document-level judging experiment (G1) gave no usable signal on either model (D-248). The gate above is the next step.

### Which benchmarks count

On 4 November 2026 the operator cancelled CUAD and ContractNLI for all further development work, for poor fit, after their development scores were known (D-S34, applied in D-226 in docs/loop/DECISIONS.md); the record gives no reason beyond poor fit. The gate (D-S92, 9 November 2026, D-371) is read on ContraDoc and SciTab only. PUBHEALTH is a separate out-of-domain check, not part of the gate, and CLadder and Corr2Cause are a causal probe, an indicator rather than a Shimmer benchmark (D-335, D-357); as of 11 November 2026 none of the three has been measured.

### The state on 18 November 2026

This is the README's former "Where Shimmer is now" section as it stood on 18 November 2026, kept for the record; the first results above replace it.

**Version 1.0 is not released yet.** It waits for the new targets, which are not yet written (see D-992 and D-995, 26 November 2026); the full release is tied to them, not to the old 0.60 bar (D-709, not reached, retired for M10 and M4 only; M1 keeps its target). On the development set the main measure stands at 0.419. No final test, release or ablation starts before the new targets are written and reached.

**Since 15 November.** The full gate ran green on Lambda on the code pushed on 17 November. A development run on two ContraDoc documents showed that the faster inference engine (vLLM) hands the GPU back before every other model loads: every entry reached its end with no failed call, at one server restart of about two minutes per document. Four launch hazards met during the night runs are fixed, each with its own gate check.

**Which code these documents describe.** The code on GitHub's main branch is the loop's merged and checked state, pushed as one snapshot commit (tag `code-2026-11-15-a`) after a pre-push scan. Later code changes are pushed the same way, with their documents (D-488, D-650).

**Then.** No gate result existed yet. Every figure Shimmer had was development, exposed and in-sample.

- A second steering read on a quick subset of the gate set did not pass: too many entries were void on integrity. No figures from it are quoted, because a void read measures the run, not the system. (The first results above give a later read of the same quick subset, run on 18 November; it is void on integrity too and does not count.)
- One cause of that is found: a retry step re-asked a refused extraction with a narrower context than the one its answer was checked against, so good answers were refused. The fix is written and is now being proven on development items before it is read again.
- Most remaining misses came from parts that Python compared and found consistent, so no model was asked there. A model is now asked in those places too, and its answer stays marked as not checked by Python. Where arithmetic or a field check can decide, Python still decides.
- A faster inference engine, vLLM, scored as well as the current engine on development items and is being built into the pipeline, one part at a time, each part checked against correct answers before use.
- Every parser and scorer is being made tolerant of answer form (spaces, case, quotes, a number written for a string, code fences), the same way for every system compared, so that no answer is dropped for its form alone. No scored measurement runs until this is done.

### Our negotiation benchmark

Beside the public benchmarks, Shimmer is building its own benchmark for multi-round negotiation drafts:

- each item's answer comes from what the parties actually did in the real next round, not from a judgement written afterwards;
- agent labels are checked twice, by two agents of different model families, with a third for ties, and their agreement is reported;
- the items, the labels and the scorer are frozen before any system is run on them; the benchmark is to be published with its scorer (for sources whose terms do not allow the texts to be shared, the source links instead, so anyone can fetch them and rerun);
- a small pilot has run. It is indicative only, below the size needed for a claim; it is used to find and fix faults in the measurement, never to tune the system. Its first results, labelled as such, are in the first results above.

## Development results to 31 October 2026 (development, exposed)

Purpose: development measurement and run health, on exposed material, with no seal and no manifest.

**Every figure on this page is a development figure on exposed material.** The documents were seen while Shimmer was being built, the samples are a handful of documents per benchmark, and one run per document is counted; runs that failed integrity were re-run up to twice (L12c re-ran five entries once more, which this page does not score; see the L12b section). No figure here is a held-out or sealed result, and none supports a claim about accuracy on unseen material. Sealed results, when they exist, are added to this page beside these and replace nothing on it.

**In one sentence.** On the four public benchmarks measured, Shimmer scores below the bare model on two (ContraDoc, and CUAD, where it found none of the gold flags), ties it on ContractNLI on precision, recall, F1 and accuracy (the bare model leads only on correct refusals, 5 of 11 against 0), and is about even on SciTab (F1 0.571 against 0.600); it leads only on the synthetic suite (F1 0.875 against 0.614), whose rules are the kind its own computations were built for. On the public benchmarks the rule items go instead to judging calls by PRACTICE_AUDITOR on the local auditor model, and in L12's six B3 entries 686 of its 803 answers copy the filled example in its own contract (VIOLATION, missing_field), 409 of 410 on CUAD; the quote rule refuses them, so nothing is kept (the parallel track's measurement on the saved runs, 1 November). The work that addresses it comes after v1: a document-level judging experiment (G1) and a Python-only refusal of answers with no quote, figures or earlier version behind them (R1), recorded as D-S22 in docs/loop/DECISIONS.md (D-176), then the sealed evaluation.

**Which benchmarks count after this page (note of 11 November 2026).** The four public benchmarks above were measured in development. On 4 November 2026 the operator cancelled CUAD and ContractNLI for all further development work, for poor fit, after their development scores on this page were known (D-S34, applied in D-226 in docs/loop/DECISIONS.md); the record gives no reason beyond poor fit. FinDVer was left where it was (D-226). The gate that decides whether the fresh set is read (D-S92, 9 November 2026, D-371) uses ContraDoc and SciTab only. PUBHEALTH is a separate out-of-domain check, not part of the gate, and CLadder and Corr2Cause are a causal probe, an indicator rather than a Shimmer benchmark (D-335, D-357); none of the three has been measured yet. Nothing on this page was changed by these decisions.

Built on 31 October 2026 from runs already done (L4a to L12b), revised on 2 November 2026 (L12c is listed but not scored: no committed record holds its scores). No launch was made for this page. The saved run outputs and builds behind it were lost in the 16 November 2026 data loss on the build machine (D-704): the older development figures on this page can no longer be re-scored; only their recorded results remain. These development runs were not preregistered. For sealed results, the order of preregistration, freeze and sampling will be attested only by the project's local records.

## How to read the tables

- **Arms.** B3 is Shimmer, the whole pipeline in paired review. B1 is the bare model: the main reading agent's model given one fixed prompt per item and no pipeline. "B1 tuned" carries the producer's tuned adapter; "B1 base" is the same model without it, and exists only where a run made it.
- **Benchmark mode and as shipped** (docs/benchmarks/SCORING_MODES.md, decisions D-113 and D-S13 item 9). Benchmark mode counts every model judgement the pipeline shows as advice as a finding; it is the main figure. As shipped is S-8: only Python's findings, every model-written record left out. A user's review is the same in both; advice stays labelled as advice. **This scoring rule was chosen after development scores had been seen.**
- **A finding** is an item labelled with the benchmark's flag class: ContractNLI contradiction, SciTab refutes, ContraDoc contradictory, CUAD absent, FinDVer refuted, the synthetic suite violated. Precision, recall and F1 are those of the flag class. "n/a" means the arm flagged nothing, so precision is undefined.
- **Correct refusal rate**: of the items whose gold label is the benchmark's "cannot be settled" class (ContractNLI not mentioned, SciTab not enough info), the share the arm labelled with that class. ContraDoc, CUAD and FinDVer have no such class.
- **Time per document**: the workload minutes of the run on the instance (model loading included), from each entry's own timing record. A B1 entry that ran two checkpoints counts half its minutes for each (D-096).
- **Cost per correct finding**: the arm's workload minutes on the set at 1.29 USD an hour, divided by its correct findings (D-096's method: no 1.3 margin, no session overhead). Session overhead (about 15 minutes a launch and 2 minutes an entry, measured) would raise every figure. "none" means no correct finding.
- **Which run counts.** For each document, the latest run. Where a run failed execution integrity and was re-run, the re-run is used and named; where the latest run still failed, it is used, named as failed, and its document is listed below each table. The first runs are shown beside the re-runs.

## Summary (development, exposed)

| Benchmark | Sample | Arm | Precision | Recall | F1 | Correct refusal | Min per document | USD per correct finding | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|
| ContractNLI | 2 agreements, 34 items | B3 benchmark mode | 0 of 5 (0.000) | 0 of 2 | 0.000 | 0 of 11 | 63.5 | none | plain Shimmer (`2b585af`) |
| | | B3 as shipped (S-8) | n/a (0 flagged) | 0 of 2 | n/a | 0 of 11 | 63.5 | none | plain Shimmer (`2b585af`) |
| | | B1 tuned | 0 of 3 (0.000) | 0 of 2 | 0.000 | 5 of 11 | 5.4 | none | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| SciTab | 3 tables, 14 claims | B3 benchmark mode | 4 of 7 (0.571) | 4 of 7 (0.571) | 0.571 | no gold item | 4.4 | 0.070 | plain Shimmer (`d50b299`, `2b585af`) |
| | | B3 as shipped (S-8) | n/a (0 flagged) | 0 of 7 | n/a | no gold item | 4.4 | none | plain Shimmer (`d50b299`, `2b585af`) |
| | | B1 tuned | 3 of 3 (1.000) | 3 of 7 (0.429) | 0.600 | no gold item | 1.8 | 0.039 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| ContraDoc | 3 documents, 3 items | B3 benchmark mode | n/a (0 flagged) | 0 of 1 | n/a | no class | 5.7 | none | plain Shimmer (`2b585af`, `d6ce19a`) |
| | | B3 as shipped (S-8) | n/a (0 flagged) | 0 of 1 | n/a | no class | 5.7 | none | plain Shimmer (`2b585af`, `d6ce19a`) |
| | | B1 tuned | 1 of 1 (1.000) | 1 of 1 (1.000) | 1.000 | no class | 0.9 | 0.060 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| CUAD | 1 contract, 41 categories | B3 benchmark mode | n/a (0 flagged) | 0 of 34 | n/a | no class | 109.2 | none | plain Shimmer (`d6ce19a`) |
| | | B3 as shipped (S-8) | n/a (0 flagged) | 0 of 34 | n/a | no class | 109.2 | none | plain Shimmer (`d6ce19a`) |
| | | B1 tuned | 24 of 27 (0.889) | 24 of 34 (0.706) | 0.787 | no class | 9.7 | 0.0087 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| FinDVer | 1 filing, 1 item | all arms | not measured | not measured | not measured | no class | B3 97.7, B1 13.4 | none | B3: plain Shimmer (`344522f`); B1: reference, not Shimmer (bare 7B model) |
| CUAD-claim | | | not run | | | | | | not run |
| Synthetic suite | 20 bundles, 96 items, 48 planted rule items | B3 benchmark mode | 42 of 48 (0.875) | 42 of 48 (0.875) | 0.875 | not measured | 10.6 | 0.109 | plain Shimmer (`d6ce19a`, `2b585af`, `55f1dd1`) |
| | | B3 as shipped (S-8) | 40 of 40 (1.000) | 40 of 48 (0.833) | 0.909 | not measured | 10.6 | 0.114 | plain Shimmer (`d6ce19a`, `2b585af`, `55f1dd1`) |
| | | B1 tuned | 35 of 66 (0.530) | 35 of 48 (0.729) | 0.614 | not measured | 2.5 | 0.031 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |

Figures from different Shimmer versions are not compared.

B3 rows that include a run which still failed execution integrity after its second re-run (L12b): CUAD (its one contract) and the synthetic suite (2 of 20 bundles); each is marked failed with its cause. Five suite bundles that count as passed here passed only because Python wrote EDITOR_CLERK's missing `kind` field, a change removed at the S5 close; they are named in the L12b section, with their re-run L12c. Rows that use an L12b run are on newer code than L12 (sealed at `d6ce19a`: VERIFIER's output allowance 4,096 and the envelope constraint for VERIFIER, PRACTICE_AUDITOR and ARCHIVIST). The suite row covers families 1, 2, 3, 5 and 6; the multi-round family 4 is reported in its section. Each section below gives the counts behind every figure, the runs, the documents left out or failed, and what the figures do not show.

**Correct labels from silence.** The adapters label an item with no kept record as the benchmark's "nothing wrong" class, so B3's correct labels on these benchmarks come from saying nothing, not from detection: on L12 in benchmark mode 27 of them are of that kind (CUAD 7 present, ContractNLI 18 entailment, ContraDoc 2 not contradictory), and as shipped (S-8) the same holds (the parallel track's measurement on the saved runs, 1 November).

## ContractNLI (development, exposed)

Two development agreements, `0d98d9131a5b` (band A) and `01c9504b9c28` (band B), merged parts, 17 hypotheses each: 34 items, gold 2 contradiction, 21 entailment, 11 not mentioned.

| Arm | Run | Integrity | Accuracy (ABSTAIN wrong) | Flagged | Correct flags | Gold flags | Not mentioned, correct of gold | Min per document | Set USD | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|---|
| B3 benchmark mode | L12 re-run, both agreements | both passed | 18 of 34 (0.529) | 5 | 0 | 2 | 0 of 11 | 63.5 | 2.73 | plain Shimmer (`2b585af`) |
| B3 as shipped (S-8) | L12 re-run | both passed | 21 of 34 (0.618) | 0 | 0 | 2 | 0 of 11 | 63.5 | 2.73 | plain Shimmer (`2b585af`) |
| B1 tuned | L11 | both passed | 18 of 34 (0.529) | 3 | 0 | 2 | 5 of 11 (13 labelled) | 5.4 | 0.23 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| B3 benchmark mode, first run | L11 | both failed (semantically incomplete) | 8 of 34 (0.235; benchmark mode, while the S5 report's 9 of 34 is the earlier as-shipped reading) | 19 | 1 | 2 | 0 of 11 | 53.0 | 2.28 | plain Shimmer (`d50b299`) |
| B3 as shipped (S-8), first run | L11 | both failed | 21 of 34 (0.618) | 0 | 0 | 2 | 0 of 11 | 53.0 | 2.28 | plain Shimmer (`d50b299`) |

Figures from different Shimmer versions are not compared.

On the L12 re-run benchmark mode and as-shipped primary give the same labels (25 advice records read, none attributed through the rule map).

Earlier code, three other agreements (`04f58368963d`, `5db65ebc6ba5`, `e42dff968be2`; 51 items, gold 4 contradiction, 27 not mentioned): B3 (L6 for the first two, L4b for the third; all three semantically incomplete, never re-run) benchmark mode 16 of 51, 19 flagged, 2 correct (precision 0.105, recall 0.500), 1.74 USD per correct finding, 54.0 minutes a document; S-8 20 of 51, nothing flagged; not mentioned 0 of 27; benchmark mode and as-shipped primary agree. B1 tuned (L4a, L4b) 28 of 51, 3 flagged, 1 correct (precision 0.333, recall 0.250), not mentioned 15 of 27, 4.2 minutes, 0.27 USD per correct finding; B1 base 31 of 51, 1 flagged, 0 correct, not mentioned 16 of 27, 4.2 minutes.

**What these figures do not show.** Two agreements and two gold contradictions: no difference between arms here means anything. Under S-8 B3 says nothing about any hypothesis, and silence counts as entailment, so S-8's 21 of 34 is what an arm that answers "entailment" to everything scores; it is not a reading. B3 never labels "not mentioned" (it is reached only through a refusal, and none occurred). Every B3 flag comes from a model-written record. The model-text review of L11 sampled 15 of the 526 model texts written across its eight documents (ContractNLI, SciTab and ContraDoc together): The first-run figures are from runs that failed integrity. Reviews of model-written texts, one per launch, each a seeded sample of 15 (docs/loop/stages/S05_REPORT.md: L11 at about line 198, L8, L12 and L12b in the table at about lines 311 to 328): L11 (ContractNLI, SciTab and ContraDoc; SciTab's counted rows for two documents come from it) 1 correct, 5 partly correct, 9 wrong; L8 (the synthetic suite) 4 correct, 9 wrong, 2 empty; L12 (the external benchmarks and the suite; ContractNLI's counted rows) 4 correct, 5 partly correct, 6 wrong; L12b (re-runs) 2 correct, 1 partly correct, 12 wrong. L12c (the integrity re-run of five suite entries, not scored here) has no model-text review.

## SciTab (development, exposed)

Three development tables, `09b24267b75a`, `0e7ff50baa5f`, `26937b278860`: 14 claims, gold 7 supports, 7 refutes, 0 not enough info.

| Arm | Run | Integrity | Macro-F1 | Flagged | Correct flags | Gold flags | Answered | Min per document | Set USD | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|---|
| B3 benchmark mode | L11 for `09b24267b75a` and `26937b278860`, L12 re-run for `0e7ff50baa5f` | all three passed | 0.381 | 7 | 4 | 7 | 14 | 4.4 | 0.28 | plain Shimmer (`d50b299`, `2b585af`) |
| B3 as shipped (S-8) | same | all three passed | 0.222 | 0 | 0 | 7 | 14 | 4.4 | 0.28 | plain Shimmer (`d50b299`, `2b585af`) |
| B1 tuned | L11 | all three passed | 0.475 | 3 | 3 | 7 | 13 (1 reply not parsed) | 1.8 | 0.12 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| B3 benchmark mode, first run | L11 | `0e7ff50baa5f` failed (semantically incomplete) | 0.375 | 9 | 5 | 7 | 14 | 4.3 | 0.27 | plain Shimmer (`d50b299`) |

Figures from different Shimmer versions are not compared.

Benchmark mode and as-shipped primary agree on the re-run set (9 advice records, none attributed through the map); on the first run they agreed too.

Earlier code, two other tables (`406b855fc91c`, `f0ed2e1a4be4`; 9 claims, 4 refutes): B3 (L6, both semantically incomplete, never re-run) benchmark mode macro-F1 0.433, 3 flagged, 2 correct (precision 0.667, recall 0.500), 3.5 minutes a document, 0.076 USD per correct finding; S-8 0.238, nothing flagged. B1 tuned and base (L4a) gave the same labels: macro-F1 0.390, 1 flagged, 1 correct, 3.0 minutes, 0.127 USD per correct finding.

**What these figures do not show.** 14 claims on three tables. No gold claim is "not enough info", so the correct refusal rate cannot be computed on this sample. Every B3 refutes label is a model-written record; with them removed (S-8) B3 flags nothing. One table's first run failed integrity and was re-run in L12; the re-run passed.

## ContraDoc (development, exposed)

Three development documents, `01015e47de8a`, `027002a77443` (band A), `06cd776dcc1a` (band B): one item each, gold 1 contradictory.

| Arm | Run | Integrity | Accuracy (ABSTAIN wrong) | Flagged | Correct flags | Gold flags | Min per document | Set USD | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|
| B3 benchmark mode | L12 re-run for `01015e47de8a`, `027002a77443`; L12b (code `d6ce19a`) for `06cd776dcc1a` | all three passed | 2 of 3 | 0 | 0 | 1 | 5.7 | 0.37 | plain Shimmer (`2b585af`, `d6ce19a`) |
| B3 as shipped (S-8) | same | all three passed | 2 of 3 | 0 | 0 | 1 | 5.7 | 0.37 | plain Shimmer (`2b585af`, `d6ce19a`) |
| B3 benchmark mode, L12 | L12 re-run, all three | `06cd776dcc1a` failed (semantically incomplete) | 2 of 3 | 0 | 0 | 1 | 6.8 | 0.44 | plain Shimmer (`2b585af`) |
| B1 tuned | L11 | all passed | 2 of 3 (1 ABSTAIN) | 1 | 1 | 1 | 0.9 | 0.06 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| B3 benchmark mode, first run | L11 | all three failed | 3 of 3 | 1 | 1 | 1 | 5.4 | 0.35 | plain Shimmer (`d50b299`) |
| B3 as shipped (S-8), first run | L11 | all three failed | 2 of 3 | 0 | 0 | 1 | 5.4 | 0.35 | plain Shimmer (`d50b299`) |

Figures from different Shimmer versions are not compared.

The first run's one correct flag in benchmark mode came from a model's advice record attributed through the run's rule map, in a run that failed integrity; neither re-run made such a record. Evidence containment (the marked evidence sentence, exact containment, not the official Evidence Hit Rate): 1 of 1 in benchmark mode on the first run and on the earlier-code run below (the advice record that flagged it), 0 of 1 in every other row.

Earlier code, two other documents (`077164cc8a97`, `c7f1d5f10f35`; gold 1 contradictory): B3 (L6, both semantically incomplete, never re-run) benchmark mode 2 of 2, 1 flagged and correct, 0.22 USD per correct finding, 5.2 minutes a document; as shipped (S-8, and the as-shipped primary) 1 of 2 with 1 answered, nothing flagged. B1 tuned (L4a) 1 of 2, nothing flagged; B1 base 0 of 2 (1 ABSTAIN), nothing flagged; 0.7 minutes a document each.

**What these figures do not show.** One gold contradiction in three documents; one document more or less changes every figure. `06cd776dcc1a` failed integrity in L11 and L12 and passed in L12b, on newer code than the other two documents' runs; its label is the same in all three runs.

## CUAD (development, exposed)

One development contract, `527255a5c970` (band B, 2,664 words), 41 categories: gold 34 absent, 7 present. CUAD's official ranked metrics cannot be produced; macro-F1 over present and absent is not comparable with published numbers.

| Arm | Run | Integrity | Macro-F1 | Flagged absent | Correct | Gold absent | Answered | Min per document | Set USD | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|---|
| B3 benchmark mode | L12b (code `d6ce19a`) | failed (semantically incomplete, required contract failure: VERIFIER's list ran to 4,096 tokens, open item 48) | 0.146 | 0 | 0 | 34 | 41 | 109.2 | 2.35 | plain Shimmer (`d6ce19a`) |
| B3 as shipped (S-8) | L12b | failed | 0.146 | 0 | 0 | 34 | 41 | 109.2 | 2.35 | plain Shimmer (`d6ce19a`) |
| B3, L12 | L12 re-run | failed (semantically incomplete) | 0.146 | 0 | 0 | 34 | 41 | 114.3 | 2.46 | plain Shimmer (`2b585af`) |
| B1 tuned | L10 | passed | 0.593 | 27 | 24 | 34 | 40 (41 parsed, 1 undecided) | 9.7 | 0.21 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| B3, first run | L10 | failed (semantically incomplete) | 0.146 | 0 | 0 | 34 | 41 | 98.9 | 2.13 | plain Shimmer (`55f1dd1`) |

Figures from different Shimmer versions are not compared.

**What these figures do not show.** One contract. B3 failed integrity on all three runs (L10, L12, L12b) and is used as failed. B3 recorded no absence on this contract in any run (in L10 all 410 answers on uncomputable plans were refused, D-105). In a 41-rule bundle Python's own blank-field records are set aside in the primary analysis, so CUAD's absent class is reached only through a model-written absence record and S-8 cannot flag on it. CUAD's rule means "in at least one passage", but the labeller turns one unit's absence into the document's absence, so a perfect per-unit judge replayed in Python labels all 41 items absent (7 false positives): B3's 0 of 34 against B1's 24 of 34 does not measure detection, whatever the model does, and changing the labeller is a preregistration matter, not for v1 (the parallel track's measurement on the saved runs, 1 November).

## FinDVer (development, exposed)

One development filing, `e61777d6327c` (band D), one item, run in L4b on earlier code (commit `344522f`). **Not measured**: no arm decided the item. B3 ended semantically incomplete and its item is ABSTAIN (97.7 workload minutes); B1 tuned and B1 base each ran to the 2,048-token output allowance without a label (13.4 minutes each, half of one two-checkpoint entry; D-115). The segmented B3 reading and the revised B1 prompt for FinDVer (D-115) are measured by L13, which is scheduled after v1 and has not run. **FinDVer's held-out (`test`) labels have been public since 14 July 2026** (MIT licence; docs/benchmarks/SELECTION.md, FinDVer, and docs/benchmarks/FINDVER_B1_REVISION.md), so the contamination guard the benchmark's paper relied on is gone; any FinDVer figure, here or later, is read with that in mind.

## CUAD as a claim check (development, exposed)

**Not run.** Its development measurement is part of L13, scheduled after v1 (D-133 item 3).

## Synthetic development suite (development, exposed)

The suite's generators, seeds and answer keys are in this repository, so it is exposed by construction (benchmark/dev_suite/README.md). Families 1, 2, 3, 5 and 6: ten tests and their ten clean twins, 20 bundles, 96 items (48 on tests, 48 on twins), 48 gold flag items, 134 planted flaws. Scored by the synthetic adapter; the planted-flaw counts agree with `tools/score_corpus.py` on every B3 run.

| Arm | Runs | Integrity | Precision | Recall | F1 | Planted flaws located, reason confirmed | Twin items flagged | Records on unplanted units | Min per bundle | Set USD | USD per correct finding | Shimmer version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B3 benchmark mode | L12b (code `d6ce19a`) for the 11 L12 left failed, L12 re-run for 8, L8 for `f3_s3102_bsqv` | 18 of 20 passed (5 of them only through the removed stamp, below); 2 failed (below) | 42 of 48 (0.875) | 42 of 48 (0.875) | 0.875 | 114 of 134 (0.851) | 6 | 45 | 10.6 | 4.57 | 0.109 (0.040 per confirmed flaw) | plain Shimmer (`d6ce19a`, `2b585af`, `55f1dd1`) |
| B3 as shipped (S-8) | same | same | 40 of 40 (1.000) | 40 of 48 (0.833) | 0.909 | 114 of 134 (0.851) | 0 | 0 | 10.6 | 4.57 | 0.114 | plain Shimmer (`d6ce19a`, `2b585af`, `55f1dd1`) |
| B1 tuned | L8 | 20 of 20 passed | 35 of 66 (0.530) | 35 of 48 (0.729) | 0.614 | 5 of 134 located by a quote; reason not computed | 31 | 11 | 2.5 | 1.09 | 0.031 | reference, not Shimmer: bare model B1 (the producer's 7B model with its tuned adapter) |
| B3 benchmark mode, L12 | L12 re-run for 19, L8 for `f3_s3102_bsqv` | 9 of 20 passed (2 of them only through the removed stamp); 11 failed (semantically incomplete) | 42 of 47 (0.894) | 42 of 48 (0.875) | 0.884 | 114 of 134 (0.851) | 5 | 51 | 10.9 | 4.67 | 0.111 | plain Shimmer (`2b585af`, `55f1dd1`) |
| B3 as shipped (S-8), L12 | same | same | 40 of 40 (1.000) | 40 of 48 (0.833) | 0.909 | 114 of 134 (0.851) | 0 | 0 | 10.9 | 4.67 | 0.117 | plain Shimmer (`2b585af`, `55f1dd1`) |
| B3 benchmark mode, first run | L8 | 1 of 20 passed; 10 bundles left out (VERIFIER out of GPU memory, a setup failure) | 17 of 19 (0.895) | 17 of 30 (0.567) | 0.694 | 45 of 79 | 2 | 5 | 7.3 | 3.15 | 0.186 | plain Shimmer (`55f1dd1`) |

Figures from different Shimmer versions are not compared.

Every planted flaw B3 located was located by a Python-written record (114 by Python, 0 by a model), so its location recall is the same in both modes. The repository scorer counts 0 false-positive amendments and 0 distractor hits on every B3 run, tests and twins. As-shipped primary (today's reading, before S-8) is precision 42 of 46 and recall 42 of 48 on this set (42 of 45 on the L12 set). The L12b runs changed no planted flaw found: the located and reason-confirmed counts are those of L12; benchmark mode gained one flagged twin item.

The 11 bundles that failed integrity on L12 were re-run in L12b; 9 passed and 2 still fail, each in the table as failed with its cause (D-138): `f1_s1101_cvjx` (a twin; two PRACTICE_AUDITOR replies ran to their 768-token allowance after the envelope constraint required an explanation, open item 47) and `f3_s3102_vwmj` (a test; VERIFIER's one-item-per-reference list ran to its 4,096-token allowance, open item 48).

**Family 4, multi-round (B3 only).** Four tests and their four twins, 8 bundles, run as declared multi-round cases (L12 re-run of L7's entries; all 8 passed integrity; 0.56 workload minutes a bundle). Scored by `tools/score_corpus.py` on each round's findings (the synthetic adapter does not score this key form). Every round finding is Python's, so both modes give the same figures. No B1 arm exists for these cases.

| Role | Bundles | Planted entries located | Reason confirmed | False positives (irregular round findings on no planted entry) | Distractor hits | Shimmer version |
|---|---|---|---|---|---|---|
| Tests | `f4_s4101_gdks`, `f4_s4102_nqsw`, `f4_s4103_vqjj`, `f4_s4104_rstq` | 79 of 82 | 76 of 82 (0.927) | 0 | 0 | plain Shimmer (`2b585af`) |
| Twins | `f4_s4101_bjfg`, `f4_s4102_xwpv`, `f4_s4103_kmvf`, `f4_s4104_xtxd` | 39 of 42 | 36 of 42 (0.857) | 0 | 0 | plain Shimmer (`2b585af`) |

Figures from different Shimmer versions are not compared.

**A family 4 twin is not a clean twin in a multi-round run** (open item 26). It repairs only the last round; its earlier rounds are the test's, so their breaches stay in it and its own multi-round key lists them as planted entries (the 42 above). Its 0 false positives therefore say nothing a clean twin's would: no figure here measures false alarms on a document clean in every round, and the repository scorer runs no twin check on a multi-round run.

**Correct refusal rate: not measured.** The suite's refusal entries (`expected_refusals`, the rename probes) are scored on the ordinary two-version review of the family 4 bundles, which are the probe launches L9a and L9b, scheduled after v1; the runs scored here carry no refusal entry.

**What these figures do not show.** The keys are in the repository and the generators were written by the same project, so the suite measures regressions, not recall on unseen material. Two of the twenty B3 runs used are semantically incomplete; counting only semantically complete documents (S-6), B3 locates 103 of 134 planted flaws (34 of 134 on the L12 set, where eleven were incomplete). Eleven of the latest runs are on newer code (L12b) than the other nine. B1 flags 31 items on the clean twins, which no figure above weighs against its recall. The B3 first-run figures leave out ten bundles that failed setup.

## L12b: second re-run of 13 entries (development, exposed)

L12b re-ran the 13 entries that still failed integrity after L12, in two sessions on two instances at once, sealed at `d6ce19a` (VERIFIER's output allowance 4,096 and the envelope constraint for VERIFIER, PRACTICE_AUDITOR and ARCHIVIST), so newer code than L12. 10 of 13 passed (D-138). Of the 37 B3 entries that first failed integrity in L7, L8, L10 and L11, 24 passed in L12, 10 more in L12b and 3 still failed.

**Five of those passes depended on a removed change.** Python wrote EDITOR_CLERK's `kind` field where the model had written none, and a refused EDITOR_CLERK reply fails integrity, so five entries passed only through it: L12 `f3_s3101_htmn` and `f6_s6101_pfqp`, L12b `f1_s1102_mstx`, `f5_s5102_hcvm` and `f5_s5101_bmpd`, all suite bundles. The change was removed at the S5 close (D-143). L12c (code `5c3c129`, EDITOR_CLERK under its own decoding constraint) re-ran the five: four passed and `f1_s1102_mstx` failed (VERIFIER's list ran to 4,096 tokens, open item 48). So 33 of the 37 pass on their own and 4 still fail (D-146). The figures on this page use the L12 and L12b runs of the five; their L12c runs were not scored.

| Entry | L12 | L12b | Shimmer version |
|---|---|---|---|
| ContraDoc `06cd776dcc1a` | failed: semantically incomplete, required contract failure | passed | plain Shimmer: L12 `2b585af`, L12b `d6ce19a` |
| CUAD `527255a5c970` | failed: same | failed: VERIFIER's list ran to 4,096 tokens (open item 48) | plain Shimmer: L12 `2b585af`, L12b `d6ce19a` |
| Suite `f1_s1101_vxnf`, `f2_s2101_sxwc`, `f2_s2102_pbnd`, `f5_s5101_hndk`, `f5_s5102_fpcw`, `f6_s6101_sgkh` | failed: same | passed | plain Shimmer: L12 `2b585af`, L12b `d6ce19a` |
| Suite `f1_s1102_mstx`, `f5_s5101_bmpd`, `f5_s5102_hcvm` | failed: same | passed only through the removed stamp; in L12c `f5_s5101_bmpd` and `f5_s5102_hcvm` passed and `f1_s1102_mstx` failed (open item 48) | plain Shimmer: L12 `2b585af`, L12b `d6ce19a`, L12c `5c3c129` |
| Suite `f1_s1101_cvjx` | failed: same | failed: two PRACTICE_AUDITOR replies ran to 768 tokens under the envelope constraint (open item 47) | plain Shimmer: L12 `2b585af`, L12b `d6ce19a` |
| Suite `f3_s3102_vwmj` | failed: same | failed: VERIFIER's list ran to 4,096 tokens (open item 48) | plain Shimmer: L12 `2b585af`, L12b `d6ce19a` |

Figures from different Shimmer versions are not compared.

The three that still failed after L12b, and `f1_s1102_mstx` after L12c, are recorded with their causes and are not fixed before v1 (D-S18 item 2a, D-146); each needs a decision measured on development runs.

## Left out, and why

- **SciTab, ContraDoc and ContractNLI B1 base on the current documents**: not run (L11 ran B1 tuned only). B1 base appears only on the earlier-code documents.
- **L2** (ContraDoc 5, SciTab 5) **and L3e** (ContraDoc 1, FinDVer 1): ran before D-068, when every judging answer on these benchmarks was discarded, so B3 equalled the no-finding baseline item for item; not a reading of Shimmer. Their B1 passes (L2: base and tuned, eager and sdpa measurement passes) are attention-kernel measurements; the four documents of theirs that L4a ran again appear above through L4a.
- **L4a B3** on ContractNLI, ContraDoc, SciTab: ran before D-068 and was re-run by L6 on the same documents, so L6 is used. **L4b B3** on ContractNLI `5db65ebc6ba5`: refused 6.8 minutes in (a run failure, INC-019) and re-run by L6, so L6 is used.
- **L5v, L6m, L6s2, R1, R2**: verification and replay launches, not scored runs of a benchmark.
- **The negotiation comparisons and the catalogue test** (L7, L12): regression cases from repository material, not a benchmark or the suite; they are reported in the decisions record (D-106).
- **Family 4 ordinary two-version probes (L9a, L9b), FinDVer segmented, CUAD-claim (L13)**: scheduled after v1, not run.

## How these were measured

- **Instance.** One `gpu_1x_a10` (24 GB) in us-east-1 per launch, at 1.29 USD an hour, read from the provider at each launch. Every run is an exposed run.
- **Launches used** (window, the commit its bundles were built from, billed minutes and cost from the loop's ledger, docs/loop/BUDGET.md):

| Launch | Window | Code at | Billed minutes | Cost (USD) | Used here for |
|---|---|---|---|---|---|
| L4a | from 2026-10-28 23:19 +0300 | `8b48f78` | 121 | 2.60 | B1 tuned and base, earlier-code ContraDoc, SciTab, ContractNLI `04f58368963d` |
| L4b | from 2026-10-29 11:38 +0300 | `344522f` | 204 | 4.39 | B1 on ContractNLI `5db65ebc6ba5` and `e42dff968be2`, B3 on `e42dff968be2`; FinDVer, all arms |
| L6 | 2026-10-29 | `18eee21` | 174 | 3.74 | B3 earlier-code ContraDoc, SciTab, ContractNLI |
| L11 | 2026-10-29 23:18 to 2026-10-30 02:29 UTC | `d50b299` | 191 | 4.11 | B3 first runs and two SciTab tables; B1 tuned on ContractNLI, SciTab, ContraDoc |
| L7 | 2026-10-30 02:58 to 04:01 UTC | `55f1dd1` | 64 | 1.38 | family 4 first runs |
| L10 | 2026-10-30 04:08 to 06:13 UTC | `55f1dd1` | 125 | 2.69 | CUAD B1 tuned, CUAD B3 first run |
| L8 | 2026-10-30 07:41 to 12:12 UTC | `55f1dd1` | 271 | 5.83 | suite B1 tuned, suite B3 first runs, `f3_s3102_bsqv` |
| L12 | 2026-10-30 16:26 to 2026-10-31 02:36 UTC | `2b585af` | 610 | 13.12 | B3 re-runs of 37 entries after the D-S14 fixes (contract-shaped decoding for the producer, D-116) |
| L12b a, L12b b | 2026-10-31, two sessions on two instances at once | `d6ce19a` | 178 and 114 | 3.83 and 2.45 | B3 second re-runs of 13 entries (VERIFIER 4,096, the envelope constraint; D-138) |
| L12c | 2026-10-31 from 19:09 UTC | `5c3c129` | 79 | 1.70 | not scored here: the integrity of the five stamp-only passes (D-146) |

- **Code.** The labels and scores were computed on 31 October 2026 with the adapters' `label --scoring benchmark|as_shipped` and `score` commands and `tools/score_corpus.py` at `6fa01b9` (loop/s05), on the saved run outputs, into a scratch folder. Re-labelled as shipped, the saved label sets of L11 and L10 are reproduced exactly apart from the mode name, and those of L4a, L4b and L6 exactly apart from the mode name and the setup-failure fields the adapters added later (D-084); no label or score changed. Items and scoring bundles are the builds each launch was staged from (`external/s05/L11/build`, `external/s05/L10/build`, the S5 development build). Nothing here is from an S8 run. Those builds and the saved outputs were lost on 16 November 2026 (D-704), so this reproduction can no longer be repeated; the figures stand as recorded.
- **Development detection scoring (after v1, D-S26 item 1).** The adapters now have a third, development-only mode, `label --scoring detection_dev` (decision D-194, written before any score was read with it), which no figure on this page uses yet. It reads the same records as the two modes above, labels an item only from a claim the run kept, and makes an item with no kept claim ABSTAIN, reporting those silence labels apart instead of counting them as detections; it reads CUAD's "in at least one passage" rules per document (absent only when every unit of the document lacks the clause) and reaches ContractNLI's "not mentioned" when every unit of the agreement is recorded as not settling the hypothesis. The saved development runs re-scored with it are the "before" of D-S26 item 2 (next paragraph); the preregistration is unchanged.
- **The "before" under detection scoring (D-S26 item 2, D-196).** The saved L10 (CUAD) and L11 (ContractNLI, ContraDoc, SciTab) development sets re-scored with `detection_dev`, no launch, development and exposed. B3 kept a claim on none of CUAD's 41 items, on 17 of ContractNLI's 34 (16 say contradiction, 1 of them right), on none of ContraDoc's 3 and on 9 of SciTab's 14 (all refutes, 5 right); every other B3 item is silence and scores ABSTAIN. Headlines, as shipped then detection: CUAD macro-F1 0.146 then 0.0; ContractNLI accuracy 0.265 then 0.029; ContraDoc judgement accuracy 0.667 then 0.0; SciTab macro-F1 0.375 then 0.208. B1 tuned is unchanged under this mode (its labels are its own answers): 0.593, 0.529, 0.667, 0.475. So on these four benchmarks almost every correct B3 label so far came from silence; detection by B3 is 1 of 34 on ContractNLI and 5 of 14 on SciTab, and none on CUAD and ContraDoc. Each improvement after v1 is scored on this same material against these figures (D-S26 item 3). L12 to L12c re-ran 7, 2 and 0 of these documents for integrity (B3 only); they are not a second baseline.
- **Models.** The producer is the tuned 7B checkpoint 168 under sdpa attention, prefilled in one shot (D-063), constrained to its contract on L12 and L12b (D-116), with the auditors' envelopes constrained on L12b (D-132); the auditors run on their own local checkpoints. B1 tuned and base load the same 7B model with and without the producer's adapter.
- **Decoding.** Every local model call decodes under the frozen evaluation policy its checkpoint was evaluated with (`config/decoding_policy.json`: greedy, one beam, no sampling), under strict determinism; B1 reads the same policy.
- **Agents withheld or settings changed.** FACT_CHECKER was withheld from every B3 run (`withheld_audit_agents` in the shipped `config/review_scope.json`: on an earlier test every item it returned was wrong; it is switched off, not deleted, because deleting an agent needs the operator's approval under the constitution and cannot be undone without code, while keeping it leaves the LAW-III checks unchanged). INST_FINDER was on: the sealed manifest set `SHIMMER_INST_FINDER=on` for every run (switching it off needs an amendment that is not ratified).
- **Who wrote what.** The public benchmarks' documents and gold labels are their authors' (docs/benchmarks/SELECTION.md). The synthetic suite's generators and keys, the adapters that map a run to a benchmark label and compute its metric, and the repository scorer were written by this project, by the same model family that builds Shimmer.
- **Catches that depended on a directive** (a `[scope:]` or `[requires:]` declaration) were not recorded per catch for these runs.
- **Cost.** Instance cost only; no model API cost was incurred (every model ran on the instance). The per-finding figures leave out the session overhead and the storage share (4.00 USD a month for the asset filesystem).

## Summary to 31 October 2026, as the README gave it

This is the README's former "What has been measured" section, moved here on 19 November 2026 (D-816). Its table copied the [summary above](#summary-development-exposed) and is not repeated; every figure it held (B3 in benchmark mode and as shipped, B1 tuned, minutes per document) is in that table. Every figure here is **development, exposed**.

- **B3** is Shimmer, the whole pipeline in paired review. **B1** is the bare
  model: the main reading model given one fixed prompt per item, with no
  pipeline. "B1 tuned" carries the producer's tuned adapter.
- **Benchmark mode** counts a model judgement that the pipeline shows as advice
  as a finding. **As shipped (S-8)** counts only Python's findings: it is the
  adapters' sensitivity analysis S-8, which scores a run as if every
  model-written record were absent. This scoring rule was chosen after
  development scores had been seen.
- **Every benchmark here is a pilot:** each has fewer than 30 documents and fewer
  than 100 scored decisions.
- **Purpose of these runs:** development measurement and run health, on exposed
  material, with no seal and no manifest.
- **These development runs were not preregistered.** For sealed results, the
  order of preregistration, freeze and sampling will be attested only by the
  project's local records.
- Precision, recall and F1 are those of the benchmark's flag class (for example
  "contradiction" or "refutes"). "n/a" means nothing was flagged.

What these figures do not show:

- **B3's correct labels here come from saying nothing, not from detection.** An
  item with no kept record is labelled the "nothing wrong" class; on L12, 27 of
  B3's correct labels are of that kind (CUAD 7 present, ContractNLI 18
  entailment, ContraDoc 2 not contradictory), in benchmark mode and as shipped.
- **Samples are tiny.** One to three documents per benchmark, one counted run per
  document; runs that failed integrity were re-run up to twice. One item more or
  less changes a figure a great deal.
- **Some B3 runs still failed their execution checks after a second re-run**
  and are counted as failed: the CUAD contract and 2 of the 20 suite bundles.
  Five suite bundles counted as passed did so only through a change removed at
  the S5 close (Python writing a field the model left out); re-run once more
  (L12c, not scored on the page), four passed and one failed. The results page
  names each one with its cause.
- **The synthetic suite is exposed by construction.** Its generators, seeds and
  answer keys are in this repository. It measures regressions, not recall on
  unseen material. On the suite's clean twins, B1 flagged 31 items and B3 in
  benchmark mode flagged 6; B3 in benchmark mode also wrote 45 records on units
  with no planted flaw.
- **The suite's generators were written by the same model family that builds
  Shimmer**, so the tests and the pipeline may share blind spots.
- **Public benchmark documents may have been seen by the models in training.**
- **Every B3 flag on the external benchmarks came from a model-written record.**
  Counting only Python's findings (as shipped, S-8), B3 flagged nothing on them.
  Reviews of model-written texts, a seeded sample of 15 per launch, found:
  L11 (external benchmarks) 1 correct, 5 partly correct, 9 wrong; L8 (the
  synthetic suite) 4 correct, 9 wrong, 2 empty; L12 (benchmarks and suite) 4
  correct, 5 partly correct, 6 wrong; L12b (re-runs) 2 correct, 1 partly
  correct, 12 wrong. L12c (the integrity re-run of five suite entries, not
  scored) has no model-text review. The results page says which rows each
  launch counts for.
- **Not every field a sealed result report needs is here.** The project's
  testing rules list the fields of a result report. The results page gives, for
  these development runs: the purpose, that they are exposed, the dates, the
  code commits, the models, the decoding settings, the machine and its price,
  the cost, who wrote the tests, keys and scorer, the scorer's commit, recall
  and precision, the clean-twin result, the layer that produced the catches
  (Python or a model), the withheld agent (FACT_CHECKER) and the model-text
  review. It does not give a test version or manifest hash (there is none: no
  seal), attribution counts, false positives counted in every deliverable,
  or whether each catch depended on a directive (not recorded for these runs).
  The sealed evaluation, after v1, fills every field.

**Which code was measured.** The runs were built from commits `8b48f78`,
`344522f`, `18eee21`, `d50b299`, `55f1dd1` and `2b585af`; labels and scores were
computed at `6fa01b9`. The second re-run of the entries that still failed (L12b)
was built from `d6ce19a`, which adds a decoding constraint on the output of
VERIFIER, PRACTICE_AUDITOR and ARCHIVIST and a larger VERIFIER output allowance
(4,096 tokens). So the rows that use an L12b run (one ContraDoc document, the
CUAD contract and 11 suite bundles) are on newer code than the rest; the results
page says which run each row uses. Changes made after `d6ce19a` were not
measured (L12c, built from `5c3c129`, re-ran five entries for their integrity
only; their scores were not computed). There is no release-candidate commit.

**Which schedule was measured.** Every B3 run in the table used the
`report_optimized` execution topology on the local backend profile, with paired
review (the sealed runner's arguments, `ARGV` in `tools/ordinary_final_run.py`).
The multi-round family 4 used `reference_serial` (`MULTI_ROUND_ARGV`). The
pipeline's default is `reference_serial`, and the console, the menu launchers and
the command in the [quickstart](USER_GUIDE.md#11-quickstart) do not select `report_optimized`, so an ordinary review started
from them runs a schedule no B3 figure here was measured on. The measured one
needs `--execution-topology report_optimized` and a `--topology-config` lane file
(the runner's is one lane on `cuda:0`, `TOPOLOGY` in the same file).

**History.** The reports under `docs/fix/` from September 2026 describe runs on
tests whose keys the project had read. They are history, with their dates and caveats, and are not evidence of what Shimmer can do now.

## Testing rules

The project's testing rules bind every change, run, score and public statement.
In short:

- Every test used so far is exposed, and can be used only for development and
  regression.
- A sealed test is written, checked, run and scored by separate roles. The builder
  never sees its documents, key or per-item results, and nobody changes it after
  a result has been seen.
- A sealed test is fixed by a hash recorded before the run, with the code commit
  and the scorer.
- Every report states its purpose, whether its test is sealed or exposed, and
  which layer (Python or a model) produced each catch.
- Sealed final-test figures remain the evidence bar: no number is quoted publicly
  as evidence of what Shimmer can do on unseen documents until it holds on at
  least three independently prepared tests, sealed before the run, on one code
  commit, with the spread reported. First results on development and validation
  sets may be quoted publicly when they are labelled as first results and say
  that the final test set has not been run (the operator's decision of
  19 November 2026, D-816).

The preregistration draft is
[docs/benchmarks/PREREGISTRATION.md](benchmarks/PREREGISTRATION.md) and the
benchmark choice is [docs/benchmarks/SELECTION.md](benchmarks/SELECTION.md).

## Reproducing the evaluation

- **Synthetic suite.** Regenerate it from its committed seeds and score a run with
  the repository scorer:

```powershell
py -3.12 benchmark/generators/generate.py suite dev
py -3.12 -X utf8 tools/score_corpus.py --key <answer_key.json> --run <run folder>
```

  [benchmark/dev_suite/README.md](../benchmark/dev_suite/README.md) gives the twin
  options and the multi-round form. The scorer reads a judged absence from
  Python's stamped copy only; the model's raw reply, and any answer Python
  refused, are counted apart and locate nothing.
- **External benchmarks.** The adapters in `benchmark/adapters/` build test
  bundles from a benchmark file, label a run's output and score the labels
  (`build`, `label --scoring benchmark|v2_primary|detection_dev`, `score`; the synthetic suite's
  adapter names its first command `items`). `label` also writes
  the sensitivity analyses, S-8 among them; the "as shipped (S-8)" figures above
  are S-8, not `--scoring v2_primary`, which gives today's reading and can differ
  (on the suite, precision 42 of 46 against S-8's 40 of 40). The bare-model arm
  is `benchmark/baselines/bare_model.py`. No benchmark data is committed;
  `docs/benchmarks/SELECTION.md` names each source, version and licence.
- **Runs.** Full runs go to a rented GPU through the sealed controller
  (`tools/ordinary_final_bound_cloud.py`), which refuses a launch the budget
  cannot carry. The [cloud preparation guide](CLOUD_RUN_PREPARATION.md)
  describes it.
- The run folders behind the results page were kept outside version control and
  were not published. Most of them were lost in a data loss on the build machine
  on 16 November 2026 (D-704): the older development figures can no longer be
  re-scored, and only their recorded results remain. The sealed sets, the gate
  set and the 12 November leakage fingerprint were recovered and checked against
  their recorded digests (D-705).
