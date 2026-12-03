# Causal-readiness probe: plan (D-S78)

Written 8 November 2026, before any item of either dataset was downloaded, opened or read by
anyone in this loop. Every size, stratum, seed, prompt rule, scoring rule and comparison below
is fixed here and is not changed after a read. Lane `lane/causal`, from `loop/2026-10-27`.

## 0. What this is, and what it is not

- A MEASUREMENT of whether today's Shimmer method (the model reads; Python computes) carries
  over to causal questions, as an indicator for Seckin's later causal-inference project. It is
  not a Shimmer benchmark, it is not in the preregistration, and it is reported apart from every
  benchmark result (D-S78 item 1).
- Never trained, tuned or calibrated on. No prompt, recipe, threshold, field schema or engine
  rule is changed on these items or on anything learned from them (D-S71 item 1 excludes them).
  A defect found after the read is recorded, never acted on in this loop.
- Scored once, by role C. The items and the key never pass the lead's side (lead's ruling 1,
  D-360): role B stages and seals the bundles into `_xfer\B_to_R\` and sends the keys to
  `_xfer\B_to_C\`, the run's outputs go to `_xfer\R_to_C\` unread, and the lead reads only role
  C's builder-safe summary. Nobody looks at a reply, a field fill or an answer before the single
  scoring run.
- How it moves the system toward D-S73's bar (D-S74 item 1): it does not move the SciTab or
  ContraDoc figures. It tests, on a third kind of question, the method those figures rest on
  (narrow fields filled by the model, the decision computed in Python), and costs no Claude
  lane time beyond this plan, the engine and one scoring read. Named and justified here, as
  D-S74 item 1 asks.

## 1. Datasets and licences, verified at the source on 8 and 9 November 2026

A set is used only when a statement of its data's licence was found at a source its authors
publish (ruling 2 of the lead, D-360). What was read:

| | CLadder | Corr2Cause |
|---|---|---|
| Paper | Jin et al., "CLadder: Assessing Causal Reasoning in Language Models", NeurIPS 2023, arXiv:2312.04350 (v1, 7 December 2023; v3, 17 January 2024) | Jin et al., "Can Large Language Models Infer Causation from Correlation?", arXiv:2306.05836 (v3, 17 April 2024); the arXiv page names no venue (ICLR 2024 per the authors, not verified here) |
| Repository and its `LICENSE` | github.com/causalNLP/cladder: "MIT License", "Copyright (c) 2023 CausalNLP" | github.com/causalNLP/corr2cause: "MIT License", "Copyright (c) 2023 CausalNLP"; the repository holds code only (its `data/` folder holds one README pointing to the root README) |
| Data with a stated licence | `data/cladder-v1.zip` in that repository (README: "Version: v1", "Date: 2023-05-25"; main file `cladder-v1-balanced.json`), covered by the repository's MIT licence | the authors' Edmond record "Supplementary data for Corr2Cause", doi:10.17617/3.VYGWHY, file `corr2cause_supplementary.zip`, version 3 (2024-01-10), licence "CC0 1.0" (read from the record's metadata) |
| Data with no stated licence (not used) | the Hugging Face dataset `causalnlp/CLadder` (v1 and v1.5 files): its card has no `license` field and no statement, and the dataset repository holds only `data/`, `.gitattributes` and `README.md`, no licence file | the Hugging Face dataset `causalnlp/corr2cause`: no `license` field, the card body reads "TODO", no licence file in the listing |

So **CLadder v1** from the repository's zip, and **Corr2Cause** from the Edmond record. CLadder
v1.5, the version of the paper's latest table, is not used: no statement of its data's licence
was found. Role B confirms each statement again at download, and stops for a set if any source it
reads names a non-commercial, no-derivatives or restricting term (H13).

Versions and splits (fixed now):

- **CLadder v1**, `cladder-v1-balanced.json` from `data/cladder-v1.zip`. The repository's README
  gives 10,112 questions for it; the arXiv v1 paper gives 10,560 for "v1.0". Role B counts the
  file and reports both figures beside its count; the draw is from the file. No train or test
  split exists; the whole set is the evaluation set in the paper.
- **Corr2Cause**, the test split inside the Edmond zip (1,162 items in the paper). If the zip holds
  no file role B can identify as the test split by its name, role B stops and reports the file
  names only. The train split is never touched.

## 2. Strata and sample sizes, fixed before any read

### 2.1 CLadder: by rung, then by query type

Three rungs, 144 items each, **432 items**. Within a rung the items are spread equally over the
rung's query types, as the repository's README lists them for v1:

| Rung | Query types | Items per type |
|---|---|---|
| 1 (association) | `correlation`, `marginal`, `exp_away` | 48 |
| 2 (intervention) | `ate`, `backadj`, `collider_bias` | 48 |
| 3 (counterfactual) | `ett`, `nde`, `nie`, `det-counterfactual` | 36 |

Rules written now: a query type that v1 does not contain has its share given equally to the
rung's other types (rounded down, the remainder to the types in the order above); a type with
fewer items than its share gives all of its items and the shortfall is given the same way; no
item is drawn from another rung or version. Rung figures are reported both as drawn (equal per
type) and reweighted to v1's own query-type mix within the rung (role B sends the counts), and
the reweighted figure is the one put beside the paper's.

### 2.2 Corr2Cause: by relation class

Six relation classes, the paper's (Section 3.5, Table 2): Is-Parent, Is-Child, Is-Ancestor
(excluding parents), Is-Descendant (excluding children), Has-Confounder, Has-Collider. **50
items per class, 300 items**, from the test split, with the class's own valid and invalid mix
left as it is (no balancing by label: F1 depends on the positive rate, and the published F1 is
on the natural rate). Role B reads the class off the hypothesis template the paper's Table 2
gives; a hypothesis matching no template, or more than one, is excluded and counted. A class
with fewer than 50 test items gives all of them; there is no top-up from another split.
Overall figures are reported as drawn and reweighted to the test split's class mix.

### 2.3 The power calculation

The comparison that fixes the size is the PAIRED difference between the two arms on the same
items, by the exact McNemar test (two-sided alpha 0.05), whose power governs (ruling 5, D-360).
Planning assumptions, chosen before any read and not published figures: B1 near 55 percent and
the Shimmer way near 70 percent, so a difference of 0.15, with discordant pairs p10 = 0.25
(Shimmer right, B1 wrong) and p01 = 0.10. For reference only, Section 6's CLadder v1 rows put the
open models at 45.22 (LLaMa) and 45.54 (Alpaca) and GPT-4 at 64.28 overall.

Exact power, computed by summing over the number of discordant pairs D ~ Binomial(n, 0.35) and,
given D, the exact two-sided binomial test of b ~ Binomial(D, 0.25 / 0.35) at alpha 0.05 (a
rejection counted only in the planned direction):

| n | 110 | 120 | 130 | 135 | 140 | 145 | 150 |
|---|---|---|---|---|---|---|---|
| power | 0.725 | 0.769 | 0.807 | 0.823 | 0.838 | 0.852 | 0.864 |

The normal approximation's 120 gives only 0.769 exactly; the lead's ruling named about 140.
**144 per rung** is taken so each rung's types stay equal (48 or 36 per type), exact power about
0.84.

- **CLadder:** 144 per rung, 432 in all. The primary is overall (section 5): at 432 its exact
  McNemar power under the assumptions above is 0.9997. The rungs are a secondary family of four
  under Holm, so the smallest rung p is held to 0.0125: per-rung exact power at 144 is 0.678 at
  0.0125, 0.721 at 0.0167, 0.770 at 0.025 and 0.849 at 0.05 (computed 9 November). The rung
  figures are reported with that power stated, never as the result. At an accuracy of 0.6 the 95
  percent interval on a rung is about plus or minus 8 points (Wilson reported).
- **Corr2Cause:** 300 (50 per class). Its primary is F1 of valid by a paired bootstrap (section
  5). The number of valid items drawn depends on each class's own rate, which no published figure
  gives, so it is not forecast; role C reports it. Power of the F1 primary, simulated before any
  read (200 simulated sets of 300 items, a valid rate of 15.2 percent derived from Section 6's
  majority-class accuracy, each set's paired bootstrap with 1,000 resamples, the two arms'
  errors independent): with B1 at recall 0.48 and precision 0.21 (the GPT-4 row's profile, F1
  0.29), a fields arm at recall 0.70 and precision 0.55 (F1 0.62) is detected in 100 percent of
  sets, and one at recall 0.55 and precision 0.35 (F1 0.43, a 14-point gain) in 49 percent. A gain
  near 14 points of F1 is therefore about as likely to be missed as seen; the report says so. The
  McNemar secondary is reported with no power claim.

These sizes are final. If a figure turns out wider than planned, the report says so.

### 2.4 The draw

Seed `20261108`. The adapters' own `draw` (`benchmark/adapters/common/compare.py`, D-362): for
each stratum, written `<rung>:<query type>` for CLadder (for example `1:correlation`) and as the
release's `template` value for Corr2Cause (for example `non-parent ancestor`), the stratum's ids
sorted ascending as strings (CLadder `question_id`; Corr2Cause the record's zero-based position
among the data records, a header line not counted), then
`random.Random("20261108:" + stratum).sample(ids, k)` in Python 3.12, then sorted. A query type
the plan does not list is never drawn from and is counted. Each item then gets the adapters'
opaque item id, so no source id travels with its text. Role B draws; nobody else sees the
population.

## 3. The model, read from the registry

Both arms use one model and one checkpoint, resolved at run time by the B1 reader
(`benchmark/baselines/bare_model.resolve_reader`, profile `local`). The sealed runner runs in
model mode **final** (`SHIMMER_MODEL_MODE=final`, `tools/ordinary_final_run.py`), so for the
reading agent (`READING_AGENT`, `config/agent_registry.json`, mapped by the local profile in
`scripts/pipeline.py` to `local_producer`) the model is the producer's pinned base model from
`config/final_models.json`, and the probe's config asks checkpoint **base**: that model without the
tuned adapter, since the tuned producer was trained on the extraction contract only. Resolved
on 9 November 2026 with `SHIMMER_MODEL_MODE=final` (the reader alone, no model load): backend
`local_producer`, model `unsloth/Qwen2.5-7B-Instruct-bnb-4bit`, checkpoint `base`, model source
`config/final_models.json producer`. The run records what it resolved; if that differs, the run's
own record is the one reported. No model id is written into any file of this probe; the files
that decide it are in the freeze table (section 9).

Hardware: one type for both arms and both datasets, named in the report (D-S58 item 2, D-S78
item 2). D-S79 item 2 sets the fastest type first unless the A10 is as fast for the step; for one
model loaded once and called one prompt at a time, no measurement on this repository says which
type is faster, so the launch follows D-S79 (fastest available type) and runs the D-S82 A10
reference set beside it, both reported. The lead's instruction of 9 November names the A10; that
is recorded as a conflict with D-S79 for the lead to settle at launch. Section 7 gives the A10
figures, the only measured ones, as the upper bound in minutes.

## 4. The two arms, on the same items

### 4.1 B1: the bare model

The existing bare-model prompt form, `benchmark/baselines/b1_prompt.json` (the file bare_model.py
loads by default), with the `cladder` and `corr2cause` entries lane other-domains added before any
read (D-362; `OTHER_DOMAIN_RULES.md` section 3.5, accepted by the lead). The frozen
`b1_prompt_v2.json` is not changed. The entries, word for word:

- `cladder`: question "Answer the question at the end of the document with yes or no, using
  the numbers and the causal relations the document states." Labels: "yes: the answer to the
  question is yes.", "no: the answer to the question is no.", "undecided: the material does not
  let you decide." Undecided label `undecided`; `invite_undecided` false.
- `corr2cause`: question "Decide whether the hypothesis in this rule follows from the
  statistical relations the document states, assuming they are all the relations among its
  variables." Labels: "valid: the stated relations imply the hypothesis.", "invalid: the stated
  relations do not imply the hypothesis.", "undecided: the material does not let you decide."
  Undecided label `undecided`; `invite_undecided` false.

Each item is the adapters' bundle (one document, one rule): CLadder's document is its given
information and question joined by one line feed, under the fixed rule `CONV-CLAD-01`;
Corr2Cause's document is the premise, the hypothesis inside its rule. B1's prompt is rendered from
the bundle exactly as bare_model.py renders it (the same reader, conventions, reference material
and renderer; `scripts/causal_probe_checks.py` holds the two equal), and runs inside the probe's
replay pass beside the fields arm, on the same model load. One call per item, B1's decoding policy
(read by `bare_model.resolve_reader`) and B1's output allowance (`PRODUCTION_MAX_TOKENS`, 2,048,
written into the config as `b1_max_new_tokens`; the config refuses a fields allowance that differs).

### 4.2 The Shimmer way: fields filled by the model, the answer computed by Python

One call per item asks the model to fill the fixed fields of `scripts/causal_engine.py`
(`FIELD_SCHEMA`, version `causal-fields-v1`) as one JSON object, with the schema and the item's
text in the prompt and nothing else. The prompt is `benchmark/baselines/causal_probe_prompt.json`
(`fields`): a system turn holding the dataset's half of `FIELD_SCHEMA` and one invented example
(letter-named variables, written for this probe, the same for every item of a dataset, and
refused at loading unless the engine computes it), and a user turn holding the item's text. The
same decoding policy as B1 and the same output allowance, 2,048. The item's text is its bundle's
parts without the bundle's markup (and, for Corr2Cause, the hypothesis read out of its rule by the
adapter's own template). Every prompt is rendered by `benchmark/baselines/causal_probe.py build`
from the adapters' build, never reading an answer key, and is re-rendered and held to its digests
when the file is loaded.

- CLadder (`graph_query`): the variables (each observed or not), the cause and effect edges, the
  stated quantities (probability of a variable's value given others, under an intervention or
  not), the structural equations as truth tables where the text states deterministic ones, the
  observed facts, and the query: its kind from a fixed list, the treatment and the TREATMENT LEVEL
  the question asks about (every contrast is that level minus the other, so "would Y be more
  likely had X been 0" is level 0, compare greater), for the effect on the treated the GROUP's
  level, the outcome and its value, mediator, conditions, candidate adjustment sets, and the
  comparison with a reference: greater, less, EQUAL or NOT EQUAL (so "does it mean X does not
  affect Y" is equal to 0). The schema states each kind's quantity in words the model reads.
- Corr2Cause (`independence_query`): the variables, whether the premise lists all relations, the
  stated dependence and independence statements with their conditioning sets, and the
  hypothesis (a relation from the paper's six, between two named variables).

Python then computes: for a graph query, the estimand by direct lookup, the truncated
factorisation, backdoor adjustment, front-door adjustment or, last, the instrument ratio (which
assumes a homogeneous effect and is recorded as such on the result), or by abduction, action and
prediction on the stated equations; for an independence query, the Markov equivalence class
from the stated independences (PC-style skeleton and colliders, every orientation checked
against every stated statement), and whether the hypothesis holds in every member. Nothing the
model writes is the answer. Fields that are incomplete, a graph that does not identify the
query, a tie (above or below within 1e-9 of the reference), or statements no graph fits, give a
REFUSAL with its reason, never a guess.

Factor record (D-S82), written by Python into the decision (`compare.py decide`, `factor_record`): the arms
differ in two factors at once, the prompt (fields against a label) and the computation (Python
against the model); items, model, checkpoint, decoding policy, output allowance, path and hardware
type are the same. A difference between the arms is reported as JOINT, never attributed to Python
alone. No isolating run is planned in this probe.

### 4.3 The cloud reference arm (D-S102 item 2)

The same items through a cloud reference model, so the page carries the system, B1 and the cloud
reference on the same items. The sealed prompts files are test material, so **role R** runs the
arm from `_xfer\B_to_R\` (D-398), never a lane and never role C: role C holds the keys and so must
not generate replies (D-388's "role C" corrected). No builder-side agent, this lane included,
holds the prompts before the read (H17, the lead's ruling 1, D-360). It is the one place the
probe's items go to an outside service; whether they may at all (D-S35 against D-S102 item 2) is
put to Seckin with the D-S106 question, the lead recommending yes (public benchmark data, read
once). It is built as if yes.

Committed before role B's freeze and in the freeze table (D-398 item A):

- the runner `benchmark/baselines/causal_probe_cloud.py`: `causal_probe.run` with a cloud backend
  of `LocalBackend`'s interface, so its pass folder is the local passes' form
  (`causal-probe-measurement-v1`, one reply record per prompt with its text and `backend_ok`) and
  role C's `judge` and the adapters' scorer read it unchanged;
- its declaration `causal_probe_cloud.json`: the model is the registry's for `cloud_reference`'s
  seat, the same cloud reference as every other set's (D-394), today `claude-opus-4-8`, read from
  the registry and resolved live, never typed; temperature 0; the allowance 2,048 tokens, as the
  local arms (D-399; section 7 gives the 512-token option D-398 named); no retry;
- its ceiling `causal_probe_cloud_budget.json`: Seckin's credit, 61.69 USD (D-S106 item 3), counted
  against every earlier paid run in the shared spend store; a ceiling, not a permission.

Before any billed request, as `cloud_reference.run`: Seckin's yes in words (`--seckin-approved`,
D-S106 item 2, recorded); the deprecations page reading; the key from the credential file only
(`agent_wrapper.load_api_keys`), every prompt scanned for it; the model resolved live and its
record read; the prices equal to the recorded row; the cap within what is left of the ceiling. Each
call's worst case must fit under the cap, else the pass stops cleanly; a provider error (a credit
refusal among them) stops it cleanly too. Every stop is resumable: a later pass of the same prompts
file in the same folder asks only what was not answered, and only on the same resolved model and
decoding settings (`causal_probe.same_run`: a chunk of another model never merges, D-400). A pass
asks at most `--chunk-prompts`, whose worst case at the planning estimate is at most the credit
left less 10 percent (`causal_probe_cloud.check_chunk`, D-400); the chunk sizes are in section 7. A
cloud arm cut short is reported as "incomplete: n of N" (`cloud_pass.json`'s `answered` and
`of`), never scored as complete. The folder is outside the repository; the
spend line is appended on any exit; it prints counts and timings only. Proved on a stand-in client
in `scripts/causal_probe_checks.py`. Its replies are judged by the same `causal_probe.py judge` and
scored by the same adapters' scorer as their own arms, reported beside the local arms, labelled,
and enter no `compare` or `decide`.

## 5. Scoring, once, by role C

Role C scores (`docs/loop/stages/CAUSAL_PROBE_ROLE_C.md`): it alone reads the keys and the replies,
with the frozen `benchmark/baselines/causal_probe.py judge` and the adapters' scorer (`label`,
`label-fields`, `score`, `report`, `compare`, `decide`, D-362), whose digests are in section 9; the
lead reads only C's builder-safe summary (aggregates, no item id, no reply, no reason by kind).

**One primary comparison per set**, fixed now (D-376 carried in, 9 November 2026). Each set is
judged on its own primary; the two are never joined into one claim:

- **CLadder:** overall accuracy, the Shimmer way against B1 on the same 432 items, exact two-sided
  McNemar at alpha 0.05. **The rule:** met when the Shimmer way is right on more items and p is at
  most 0.05; otherwise not.
- **Corr2Cause:** F1 of the valid class (any label not valid read as invalid), the Shimmer way
  minus B1 on the same 300 items, with a PAIRED bootstrap 95 percent interval on the difference
  (items resampled together, 10,000 resamples, seed `20261108`, the 2.5 and 97.5 percentiles;
  `compare`'s `primary`). **The rule:** met when the interval's low end is above zero; otherwise
  not.

Written by `compare.py decide` under `primary`. A partial comparison is REFUSED: unless every
item the draw drew (its sample file's `drawn` counts, 432 and 300 when no stratum is short) is in
both arms, `decide` writes no verdict (`compare.complete`, `planned_from_sample`), and the
figures of the pass that stopped short are reported with their counts as incomplete. This replaces the reading of
`OTHER_DOMAIN_RULES.md` section 3.6, as that section allowed.

**The secondary family**, Holm-adjusted together (`decide`'s `secondary`): the exact McNemar test
in each CLadder rung (three), and Corr2Cause's exact McNemar on per-item correctness (an item with
no prediction read as invalid), labelled secondary by `compare` (`mcnemar_role`). No other
comparison is made a result after the read.

Figures, each arm:

- **CLadder**: accuracy (correct yes or no over all items, a refusal or an undecided counting as
  wrong, as the paper's accuracy has no abstention), overall and by rung (both as drawn and
  reweighted), by query type, with Wilson 95 percent intervals; coverage (items answered) and
  accuracy on answered items.
- **Corr2Cause**: F1 of the valid class, precision, recall and accuracy, a refusal or undecided
  counting as a prediction of invalid (so it can lower recall and never raise precision), overall
  and by class, as drawn and reweighted, bootstrap 95 percent intervals; coverage. The number of
  valid items drawn depends on each class's own rate, which no published figure gives, so it is
  not forecast; C reports it.
- **The Shimmer way's refusals by reason** (full report only), from the engine's own reason codes,
  with items where the fields parsed but the engine refused counted apart from replies that did
  not parse, so a reading failure and an identification refusal are never mixed.
- **Time** (D-S80, D-S81: measured and reported, not part of success): seconds per item per arm
  on a warm machine, against the 15-second benchmark-question figure and five times B1.

## 6. Published figures for comparison (D-S73)

None of these is like for like: the sample is 432 or 300 items, not the whole set; the prompts
differ; the models differ. Each is printed beside the result, and drawn on the page as a labelled
reference line (D-S102 item 2) with its source and every setting difference named; never as a
comparison won or lost.

CLadder v1 ("v1.0"), accuracy in percent, Table 2 of arXiv:2312.04350v1 (7 December 2023),
on the paper's 10,560 questions of v1.0; this probe draws from the repository's
`cladder-v1-balanced.json`, whose README gives 10,112, so even the item population may differ:

| Model (label per D-S73) | Overall | Rung 1 | Rung 2 | Rung 3 |
|---|---|---|---|---|
| Random | 49.27 | 50.28 | 48.40 | 49.12 |
| LLaMa (open model; size as the paper states it, not checked here) | 45.22 | 63.33 | 31.10 | 41.45 |
| Alpaca (open model; size as the paper states it, not checked here) | 45.54 | 63.33 | 31.57 | 41.91 |
| GPT-3.5 (frontier reference, not comparable size) | 61.71 | 65.12 | 69.90 | 54.11 |
| GPT-4 (frontier reference, not comparable size) | 64.28 | 53.94 | 81.87 | 63.11 |
| GPT-4 + CausalCoT (frontier reference with the paper's prompting method) | 66.64 | 61.67 | 86.13 | 58.23 |

For context only, not compared: the same paper's v3 (17 January 2024) reports on v1.5, a version
this probe does not use, GPT-4 62.03 and GPT-4 + CausalCoT 70.40 overall.

Corr2Cause test split (1,162 items), in percent, Table 4 of arXiv:2306.05836v3:

| Model (label per D-S73) | F1 | Precision | Recall | Accuracy |
|---|---|---|---|---|
| Random (uniform) | 20.38 | 15.11 | 31.29 | 62.78 |
| RoBERTa MNLI (open, small, not fine-tuned on the task) | 22.79 | 34.73 | 16.96 | 82.50 |
| GPT-3.5 (frontier reference, not comparable size) | 21.69 | 17.79 | 27.78 | 69.46 |
| GPT-4 (frontier reference, not comparable size) | 29.08 | 20.92 | 47.66 | 64.60 |
| RoBERTa-Large MNLI fine-tuned on the train split (trained on the task; this probe never is) | 94.74 | 92.24 | 97.37 | 98.35 |

Whether the Edmond zip's test split is the same 1,162 items as the paper's is recorded by role B
(its count), not assumed.

### 6.1 The search for comparable systems (D-S73 item 2), 9 November 2026

Searched: the two benchmark papers, and the web for agentic, tool-using or structured systems on
CLadder and Corr2Cause with open models of 7 to 8 billion parameters. Read at the sources named;
figures as the sources state them:

| Source | Benchmark and setting | Open model of comparable size | Figure | Comparable? |
|---|---|---|---|---|
| Yu and Zhou, "Caliper", arXiv:2606.04915v1 (3 June 2026), Table 1 | CLadder, version not stated, the commonsensical subset, 500 per rung, direct prompting, first-token yes or no | Qwen2.5-7B; Mistral-7B-v0.3; Llama-3.1-8B | accuracy by rung (association, intervention, counterfactual): 48.8, 61.8, 56.8; 50.4, 58.4, 55.6; 50.2, 59.8, 53.8 | a bare model, no tool, no structure: the nearest B1-like figure, not an agentic system; other subset, other version, other scoring |
| Roy and Parbhoo, arXiv:2605.27567v1 (26 May 2026), Table 4 | Corr2Cause, 7,524 test samples, macro-F1 over the six relation classes | LLaMA-7B | zero-shot 26.8; with its agentic loop (A-CBO: LLM hypotheses, a Bayesian loop over candidate graphs, the LLM as an interventional oracle) 72.6 | an agentic system on an open 7B model, but another split, another metric (macro-F1 over classes, not F1 of the valid class), and its Table 2 gives a different accuracy for the same row; not like for like |
| PC-SubQ, arXiv:2412.13952 (read from the search summary, not at the source) | Corr2Cause, PC-algorithm subquestion prompting | none (Gemini, PaLM 2, GPT models) | PaLM 2: F1 0.30 to 0.64 | closed models only |
| arXiv:2507.23488, modular in-context learning (read from the search summary, not at the source) | Corr2Cause | none (o3-mini) | F1 83.83 | closed model only |

So no agentic or tool-using system on an open model of comparable size has a published figure on
the same setting as this probe for either benchmark. Under D-S73 item 2 the bar is B1 on the same
items; the Caliper and A-CBO figures are printed beside the result as the nearest, with their
differences named, and never as a like-for-like comparison.

## 7. The seal plan and the forecast, per arm

Two sealed B1 bundles (one per set), each one replay pass holding both local arms on one model
load; the cloud reference arm is role R's run of `causal_probe_cloud.py` on the same sealed
prompts files (section 4.3, `CAUSAL_PROBE_ROLE_R.md`).
Machine type: the fastest available type first (D-S79 item 2, the lead's settlement), with the
D-S82 A10 reference set beside it; both arms of a comparison on one type. Calls: B1 432 + 300 =
732, the fields arm 732.

Seconds per call: about 12 on the A10, the measured figure for B1 and B3 calls with long prompts
(L4a, about 12.5 seconds a call; DECISIONS.md); 15 is forecast, the upper side, since B1 writes its
reasoning and a six-variable field fill can run to several hundred tokens. No call time is measured
on a faster type, so its minutes are the A10's, an upper bound, until the reference set times it.

| Bundle and arm | Calls | Minutes (A10, upper bound) | USD on the A10 (1.29 an hour x 1.3) |
|---|---|---|---|
| CLadder: B1 | 432 | 108 | |
| CLadder: fields arm | 432 | 108 | |
| CLadder bundle, with 15 minutes of setup | 864 | 231 | 6.46 |
| Corr2Cause: B1 | 300 | 75 | |
| Corr2Cause: fields arm | 300 | 75 | |
| Corr2Cause bundle, with 15 minutes of setup | 600 | 165 | 4.61 |
| The D-S82 A10 reference set beside a faster type (30 items of each set, both arms, 120 calls, with setup) | 120 | 45 | 1.26 |
| The leakage digest and check, on the laptop's GPU when idle, else its CPU (CAUSAL_PROBE_LEAKAGE.md section 4) | | | 0 |
| **Local total on the A10** | 1,584 | 441 instance-minutes, about 231 wall on two instances | **12.33** |

On a faster type, the cost is its live price times the same minutes (upper bound) times 1.3; at
twice the A10's price and no speed gain that is 24.66 USD, and the real figure falls with every
point of speed the reference set measures. The per-run caps follow the guard's rule at launch.

The cloud reference arm, measured on a subscription steering run (D-398 item B;
`docs/loop/stages/causal_probe_steering.json`): the probe's own prompt form built from the adapters'
INVENTED fixtures, 8 prompts answered by a Claude Code subagent (alias opus, not
`claude-opus-4-8`), no API call. Characters are measured; tokens are estimated as characters / 3.5.

- Input per prompt, measured on the fixtures: CLadder B1 2,003 characters, fields 4,757;
  Corr2Cause B1 2,152, fields 1,957. A real item's text is longer than a fixture's, so 1,000
  characters are added per prompt: 5.61 million characters over the 1,464 prompts, about 1.60
  million tokens, 8.0 USD at 5 USD per million.
- Output per reply, measured: mean 657 characters (about 188 tokens), most 972 (about 278). A
  six-variable Corr2Cause field fill is longer than the fixtures' three-variable ones, so 250
  tokens a reply is taken: about 0.37 million tokens, 9.2 USD at 25 USD per million.

| Allowance | Expected | Worst case (every reply to its allowance) | Against the 61.69 USD credit |
|---|---|---|---|
| 2,048 (the declaration, D-399; as the local arms) | **17.2 USD** | 8.0 + 1,464 x 2,048 x 25 / 10^6 = **83.0 USD** | the expected fits; the worst case does not, so the pass stops cleanly at the cap or a credit refusal, every reply kept and resumable |
| 512 (D-398's option) | **17.2 USD** | 8.0 + 1,464 x 512 x 25 / 10^6 = **26.7 USD** | fits at worst; the measured replies (most 278 tokens) fit under it, a six-variable field fill is not measured, and the allowance then differs from the local arms (a third factor in the factor record) |

The declaration holds 2,048: D-399, the later ruling, confirmed by the lead (D-400), for
comparability with the local arms; the measured replies fit either way. Seckin's "evet" is asked
with these figures.

**Chunks (D-400).** Each chunk's worst case is at most the credit left less 10 percent. At the
planning estimate (characters / 3.5 per token, input times the count margin 1.1, the full 2,048
output), the largest prompt's worst case is about 0.060 USD (about 5,800 characters: 0.009 input
and 0.051 output). With the whole 61.69 USD credit left:

| Chunk | Prompts | Worst case | Bound (90 percent of the credit left) |
|---|---|---|---|
| 1 | 900 | 900 x 0.060 = 54.3 USD | 0.9 x 61.69 = 55.5 USD |
| 2 | 564 | 564 x 0.060 = 34.0 USD | 0.9 x (61.69 less chunk 1's spend, about 10.6 expected) = about 46.0 USD |

The table assumes the whole credit is left. Other paid runs on the same credit (D-393: the gate's
B1 cloud run, about 7.4 USD, PUBHEALTH, the negotiation arm) lower it if they run first; the runner
refuses a chunk whose worst case passes 90 percent of the cap then, so role R takes a smaller
chunk: at most 0.9 x (credit left) / 0.060 prompts. After chunk 1 the provider's own token counts (`usage`, kept in
each row) replace the planning estimate in the report.

**Cost per item.** Measured on the subscription steering run as characters (input and output);
the subscription reports no token counts per reply, so tokens are the characters / 3.5 estimate,
labelled so, until chunk 1's provider counts are read.

Claude usage: none during the runs; one vekil audit of the leakage counts and one of the seal
before launch.

### 7b. Savings and the launch hold (D-S105, D-387)

No Lambda launch for the probe until D-S105 items 1a and 1b are in place and proven on a sample.
The leakage proof, the role requests and this plan go on. Per arm:

| Arm | Saved outputs it could reuse (D-S105 1a) | Other savings |
|---|---|---|
| Fields arm (local) | None on the first run: no probe item has run anywhere. A rerun forced by an infrastructure failure (never a change made on these items, section 0) reuses the saved replies of every prompt already answered, keyed on the prompts file's SHA-256, each prompt's id, `system_sha256`, `user_sha256` and allowance, and refused unless the earlier pass ran on the same resolved model and decoding settings (`causal_probe.same_run`); only the unanswered prompts run. The answers are Python's (`judge` on the saved replies), so they need no model call at all. | 1b: each set is one sealed bundle with both local arms in one model load; the two bundles can be one `--batch` session; the asset copy (MATCH) instead of the upload. |
| B1 (local) | As the fields arm, keyed the same way; the two arms share no reply (their prompts differ). | As the fields arm: the same bundle and model load. |
| Cloud reference | No Lambda. A rerun reuses its saved replies, keyed the same way with the model alias in place of the checkpoint digest, and runs in resumable chunks (D-S106 item 3). | Not a Lambda launch; role R runs it after Seckin's "evet". |
| Published line | Nothing is run. | |

- **1c:** the fastest type first (D-S79), priced by its measured cost per item once D-S104 item 2
  measures it; until then the A10 minutes of section 7 are the upper bound.
- **1d:** the probe is read once (section 0); there is no quick subset to earn a full read, and the
  lead decides whether D-S94 applies before sealing.
- **1e:** batched generation is not used: no proof of it exists for this runner.
- **New forecast:** section 7's 12.33 USD on the A10 already assumes one model load per set and the
  asset copy; `--batch` for both bundles in one session would save one setup (15 minutes, about
  0.42 USD) once proven.

## 8. The order of the work

1. Built before any read: the engine (this lane); the adapters, the B1 entries and the scorer side
   (lane other-domains, merged, D-362; the CLadder adapter corrected here for the v1 source and 144
   per rung); the fields prompt and the runner (this lane: `causal_probe.py build`, the replay
   hand-over in `replay_prompts.py`, `causal_probe.run`, `judge`), and the decision (`compare.py
   decide`; Corr2Cause's paired bootstrap is `compare`'s own `primary`, lane other-domains, D-376),
   each with neutralised proofs (`scripts/causal_engine_checks.py`, `scripts/causal_probe_checks.py`,
   the adapters' `otherdomains` checks), run by gate checks 822 and 823 (numbered at the 2 Dec 2026 merge into the lead branch, D-1162; 818 to 821 are QUOTE-CHECKED-A).
2. The sealed path for a replay pass (option a, D-362, this lane): the runner
   (`tools/ordinary_final_run.py`, a bound controller file) and the sealer admit a replay pass in a
   SEALED B1 bundle only with role B's own prompts, a member of its test archive, of the probe's
   schema; proved in `tools/ordinary_final_controller_checks.py`. The lead merges it after the
   running trainings end, and every bundle sealed before it is re-sealed (CONTROLLER-BINDING).
3. Committed and frozen, the digests in section 9; the lead tags the commit.
3a. The leakage proof (`CAUSAL_PROBE_LEAKAGE.md`, D-S100 item 2, D-S102 item 3): the lead's digest
   of the training, tuning, calibration and development rows, role B's of the fresh and gate sets,
   role B's check on the drawn candidates, the exclusions made before the build, and a vekil audit
   of the counts before any read. The lead's side is two digests: the training, tuning, calibration
   and development rows (the judge's from its sealed session files, rows and held-out only) with
   all three tests on the laptop's GPU, the encode limit set to 1,024 tokens and the rows over it
   counted; and FinDVer's development reports in a second digest, exact and shingle tests only
   (`CAUSAL_PROBE_LEAKAGE.md` section 1).
4. Role B (`CAUSAL_PROBE_ROLE_B.md`) checks the freeze, downloads, draws, builds and seals into
   `_xfer\B_to_R\`, the keys to `_xfer\B_to_C\`; role V checks the sample.
5. The launch of the two sealed bundles (counts and timings only on the console), on the fastest
   available type first (D-S79 item 2) once the wrapper fix is merged; the outputs go to
   `_xfer\R_to_C\` unread.
6. The cloud reference arm (section 4.3), role R's run of `causal_probe_cloud.py` on the same
   sealed prompts files (`CAUSAL_PROBE_ROLE_R.md`), beside the local runs and never on a machine or an hour the gate needs (D-S102 item 1).
7. Role C (`CAUSAL_PROBE_ROLE_C.md`) checks, judges and scores once; the lead reads C's
   builder-safe summary.

## 9. Frozen before role B starts

Each file's SHA-256 with CRLF folded to LF, at the commit that adds this table. Role B refuses to
start, and role C to score, unless every file at the frozen tag has its digest here
(`scripts/causal_probe_checks.py` holds the table to the files). The scorer's row is
`benchmark/adapters/common/compare.py`. The table also binds the files that decide the model, the
decoding and the allowance (the decoding policy and its protocol, `final_models`, the registry and
the local profile, `PRODUCTION_MAX_TOKENS` in `scripts/pipeline.py`), the reply records, the
embedding model's loader and the staging tool, so a change to any of them after the freeze fails
role B's and role C's checks. The cloud arm's runner, declaration and ceiling (section 4.3) and the
tools they read (`cloud_reference.py`, its price table, `model_registry.py`) are in it, committed
before role B's freeze (D-398 item A).

| File | SHA-256 |
|---|---|
| `scripts/causal_engine.py` | `0643ceab6091ebc166541a20eba2ea0c0a6ad66a1dc716f76e5afdb93b933129` |
| `benchmark/baselines/causal_probe.py` | `51f4a3d2a8eafbd6154cff30aba5dd1e7786fd58a8dd5e9d6c601629e5aeb76d` |
| `benchmark/baselines/causal_probe_prompt.json` | `459e16e1394a972420141935efbb344d2f73afd3f76d2eb99d0011e7dbfe172d` |
| `benchmark/baselines/b1_prompt.json` | `1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee` |
| `benchmark/baselines/bare_model.py` | `98bf35e64e22c32f20fe47ccfb2c62e4186f11fd6af50efd68a82ba0687ed0ee` |
| `benchmark/baselines/python_only.py` | `daf53924fd706f3ea7a0136b906395001163c5787d94e1f039d01ab926d3fa06` |
| `benchmark/baselines/replay_prompts.py` | `4bd507c3611791b74f35a03165382b71b9cdd8ccd44286dee94116ff4cf28d01` |
| `benchmark/adapters/common/prompt.py` | `9aa152f2f22f2321b0b57c646c26ac24c6935b6671bcccf335c27e519a28549b` |
| `benchmark/adapters/common/bundle.py` | `d8d1acc0ce625b91b324c980193d7865a39e003b90b02c3e7cc29c945502ad76` |
| `benchmark/adapters/common/ids.py` | `c94fa8d614f86a291fef034cd83f65a523b8646676a5ec5a06a0d7fa01fba780` |
| `benchmark/adapters/common/mapping.py` | `152ed99ce212a0a8e5324f4a3d3402a1d6897f44195674cdd09c254bc6dfd321` |
| `benchmark/adapters/common/metrics.py` | `c5c17d9bbb9641942cf4350b07b514bb9b0d63d8215ec9e2bc886db74a33bd38` |
| `benchmark/adapters/common/cli.py` | `3bc733659d36adc91dbf39aad425275f7e35cc526dbab03be7d39b5f1b220ada` |
| `benchmark/adapters/common/compare.py` | `ad6dc56ade199bb82d5e6f25615371fd2f70d018e380a4aea3af4ad38d127396` |
| `benchmark/adapters/common/leakage.py` | `df30a17475f70c2b45585571d28cf202d27b3ad492e764ea32588955fd536571` |
| `benchmark/adapters/common/overlap.py` | `5199a94f314e9b5dc29df60ff87b800c7d1b03636bbe4321d19318d6518af42e` |
| `scripts/decoding_policy.py` | `5f44626503cba8e968987321c4847c54b4f7f75fb96b0c3f5c774b22240dd028` |
| `config/decoding_policy.json` | `a51a93f054918712177e9178367c9afdd7495da735575504c2475a1294f299c6` |
| `tuning/producer_v3/evaluation_protocol.json` | `51da77c94497ef74b5f913901c20abbe965101dbbb950cb0d5b62b4c16b3cc1a` |
| `scripts/final_models.py` | `bb5fb4fce8892687d00abfef78208edc5ecef1331aeb3889dcd7c51931996e6b` |
| `config/final_models.json` | `5aab881b25efdd4b6644e0c38253dbbd3d57dc6c7216f63cffb43c7b97406ee7` |
| `scripts/pipeline.py` | `68997d8beca25593af21e88e8ae229e94d24db3bd3e3f3af9097b13790424b63` |
| `config/agent_registry.json` | `46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf` |
| `config/local_models.json` | `7d30951f44b37154deed5228755d825754802a81e9a481dc109afa3b6bba5967` |
| `scripts/reply_records.py` | `7815a79ade54c8296bc2cdbd905dd8230a5e841c023226884955010f8de4fab5` |
| `scripts/embedding_store.py` | `2aeb106c50d0453cdf70a486d162bdf42d967d0a5d1696c590e41534cecd26ea` |
| `tools/stage_workload.py` | `fa01e86f910e4eedf91bbd62003e7049298adb7a70a5167fb255df5d736a2ac6` |
| `benchmark/baselines/causal_probe_cloud.py` | `503baa0c754f05c7b47eceb439bdcd59cc31f4af10268ac962af42b338d236c2` |
| `benchmark/baselines/causal_probe_cloud.json` | `9be907516b890358d13fb801ad8963b9c0b7ce13076c1f0c3d1e0e941de48746` |
| `benchmark/baselines/causal_probe_cloud_budget.json` | `1385fa0cec3d8eb83700ea7e28a030beeffceec82432ca6b3233efd1743cde78` |
| `benchmark/baselines/cloud_reference.py` | `018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41` |
| `benchmark/baselines/cloud_reference_prices.json` | `d068009a44d410c17330af48527ef29d5e279d0f7a2d1dbc1bfc24beb8de1977` |
| `scripts/model_registry.py` | `954de80dfc3073baf2c24485a5127a06b3de5f317a653004d07e07cff8a89f63` |
| `benchmark/adapters/cladder/adapter.py` | `31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d` |
| `benchmark/adapters/corr2cause/adapter.py` | `4006ef95e28c7028d6813b76b1668dfb3f188a5a60f5308d07bdc5989c41a9fa` |

## 10. Records the lead keeps, and limitations

- **H17 incident, to be entered by the lead (D-388).** Before this lane's work, lane other-domains
  read the first rows of Corr2Cause's TRAIN split on Hugging Face to confirm its column names
  (`input`, `label`, `num_variables`, `template`) and the `Premise:` and `Hypothesis:` markers
  (`benchmark/adapters/corr2cause/adapter.py`), and read CLadder v1.5's column names from a dataset
  viewer's error message (`OTHER_DOMAIN_RULES.md` section 3.4 item 1). H17 forbids both. What was
  seen, by that record: Corr2Cause train rows (their text, labels and classes) and CLadder v1.5
  column names only. Could a test item have been seen? Corr2Cause: no, by the release's own split:
  the probe draws from the test split only, which is disjoint from the train split, so no train
  row read is a probe item; a test item could be seen only if that split were not disjoint, which
  role V checks (below). CLadder: no row of any version was opened (an error message lists
  columns), and the probe draws v1, not v1.5. Role V's check (`CAUSAL_PROBE_ROLE_B.md`
  section 10) is asked to confirm that none of the probe's drawn items is a train row (Corr2Cause's
  train and test splits are disjoint by the release's own split) and that nothing seen reached a
  prompt, rule or recipe: the markers are structural and the columns are names.
- **b1_prompt.json changed** (lane other-domains, 931e665e and 6cb7142b): four entries added
  (`cladder`, `corr2cause`, `pubhealth`, `pubhealth_four`) and the `note` changed; every other key
  and every earlier benchmark's entry is unchanged (compared 9 November against ca94aacf), so every
  earlier benchmark's rendered B1 prompt is byte for byte the same. What binds the file's digest:
  each adapter build's `parts.json` (`cut_inputs.b1_prompt_sha256`, written at build time) and each
  sealed bundle's source archive, which carries the file. A build or bundle made before 931e665e
  records the old digest; it stays valid for its own benchmark (its entry is unchanged), and a
  check that compares it with the file today must use the build's own recorded digest. The lead
  lists the open bundles and builds this touches in LOOSE_ENDS (D-S96).
- **Pretraining.** Whether the public text of either set was in the base model's pretraining is
  not shown by any test here (`CAUSAL_PROBE_LEAKAGE.md` section 5), and is stated beside every
  figure.
- **Ancestor and descendant.** The engine reads Table 2's Is-Ancestor ("causes something else
  which causes") as excluding a parent; if the release's labels count an ancestor that is also a
  parent as valid, the engine is wrong on those items. Not checked against any label (no data);
  recorded so the report can name it.

### Note 2026-12-03 09:46 +0300 (D-1289): the causal Shimmer pass commit

The causal Shimmer pass (arm E, then QS composed in Python) runs at 35ecbe911bae93f576e1f5553f4d3343c1e661e1 (tag causal-shimmer-35ecbe91), version label "new Shimmer 35ecbe91". The 35 rows of this section re-hashed LF-folded at 7eef5b61 and 35ecbe91: 0 differ at both. Reason: the D-1277 fixes merged at 35ecbe91 after the B1 pass; they do not touch the causal path. Written before any causal Shimmer reply or figure.
