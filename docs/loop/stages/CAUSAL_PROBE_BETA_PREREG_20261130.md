# Causal probe in v1.0-beta: pre-registration (30 November 2026)

Registration of the cloud reference column for CLadder and Corr2Cause in v1.0-beta. Written on
`lane/causal-beta` (code as at c2fa5a5d, on the beta freeze 4b9082c2) from the draft
`docs/loop/stages/drafts/CAUSAL_PROBE_BETA_PREREG_DRAFT_20261130.md` and the operator's answers of
30 November 2026 13:29 (G-20261130-1329, "Hepsine evet") to its four questions. The plan
(`docs/loop/stages/CAUSAL_PROBE_PLAN.md`, D-S78) stays in force for everything this file does not
change. No item of either set was read by anyone before this registration, no call was made, and no
result word ("passed", "met", "beat") is used for any outcome.

Where this file and the plan differ, this file wins on the four points below only: the Corr2Cause
split (a), the cloud arm's status (d), the size and form of the paid read (b, f) and who builds and
who runs (g). Everything else of the plan (draw rule, adapters, prompt forms, scoring functions,
leakage proof, roles C and V) is unchanged.

## (a) Which split is read

- **Corr2Cause: the development split** of the default (unperturbed) set inside the authors' Edmond
  record (doi:10.17617/3.VYGWHY, version 3, `corr2cause_supplementary.zip`, file id 246556, CC0 1.0), not
  the test split the plan's sections 1 and 2.2 name. The test split and the train split stay unread: role
  B lists every member of the zip by name and size (ROLE_B section 2, step 3b) and opens none but the one
  development file. The file is the single member whose name marks it as the default set's development
  split (the name holds `dev` or `validation`, and not a perturbation marker). None or several: role B
  stops and sends the member names only. The development file's row count is not known today; role B
  records it. No adapter change is needed: the adapter reads whatever file `--input` names and checks
  only the columns `input`, `label`, `num_variables` and `template` (a file without them stops role B).
- **CLadder v1** (`cladder-v1-balanced.json`, MIT repository zip, pinned commit
  `3d2d1169b4b939a09048a6a75956c8972a93cc38`): the set has no splits, so the whole file is the
  population. It is read **once as a reference measurement**, with no tuning, no iteration and no second
  read on it. CLadder gets no development portion; its first read is this one.
- The Corr2Cause development split is also read once for the reference column. Nothing is tuned,
  calibrated or iterated on either set from what is read (plan section 0 stays).

## (b) Draws and the 300 questions

Draw: seed `20261108`, rule as the adapters' own `draw` (plan section 2.4; `compare.draw_ids`): per
stratum the ids sorted as strings, `random.Random("20261108:" + stratum).sample(ids, k)`, then sorted.
CLadder stratum `<rung>:<query type>`, id `question_id`; Corr2Cause stratum the release's `template`
value, id the zero-based record position among the data records.

Population drawn (the sets the local arms would use if they are run later):

| Set | Items | Strata |
|---|---|---|
| CLadder v1 | 432 | 144 per rung: rungs 1 and 2, 48 per query type (correlation, marginal, exp_away; ate, backadj, collider_bias); rung 3, 36 per type (ett, nde, nie, det-counterfactual) |
| Corr2Cause, development split | 300 | 50 per class (parent, child, non-parent ancestor, non-child descendant, has_confounder, has_collider), natural valid and invalid mix kept; a class with fewer than 50 rows gives all of them, no top-up |

**The first paid read is a balanced subset of the drawn items, 294 questions** ("about 300", decision 3),
one B1-form prompt per question (the bare question, as the published figures ask it; the fields-form
prompt is not sent):

| Set | Questions | Split |
|---|---|---|
| CLadder | 144 | 48 per rung: rungs 1 and 2, 16 per query type; rung 3, 12 per query type |
| Corr2Cause (development) | 150 | 25 per class |
| Total | 294 | |

Sub-draw rule (role B makes it, from the drawn sample files, after the draw): per stratum, the drawn
ids sorted as strings, `random.Random("20261108:cloud:" + stratum).sample(ids, k)`, then sorted, with k
as in the table. A CLadder type with fewer drawn items than k gives all of them and the shortfall goes to
the rung's other types by the plan's section 2.1 rule (`compare.allocate`); a Corr2Cause class with fewer
than 25 drawn items gives all of them, no top-up. The counts actually obtained are reported beside these
numbers, and the registered numbers above are not changed after the read.

File order of the cloud prompts: alternate one CLadder prompt, one Corr2Cause prompt; within a set cycle
the strata in the order above (CLadder: 1:correlation, 1:marginal, 1:exp_away, 2:ate, 2:backadj,
2:collider_bias, 3:ett, 3:nde, 3:nie, 3:det-counterfactual; Corr2Cause: the class order above), taking each
stratum's next item. The runner asks unanswered prompts in file order, so every part holds about half of
each set, and the 6 Corr2Cause prompts beyond the 144 alternations close the file. A part cut short still
holds a balanced read.

## (c) Measure per set, and the figures it is shown beside

The cloud arm is scored by role C, once, with `causal_probe.py judge` and the adapters' scorer, on the
294 questions (a subset of the drawn items, reported as "144 of 432" and "150 of 300", never as complete
sets).

| Set | Measure | Published figures shown beside it (reference only, not like for like) |
|---|---|---|
| CLadder | Accuracy overall and by rung, a refusal or undecided counting wrong, Wilson 95 percent; by query type with counts only; coverage (questions answered) | GPT-4 64.28 overall (rungs 53.94, 81.87, 63.11); GPT-4 + CausalCoT 66.64; GPT-3.5 61.71; Random 49.27 |
| Corr2Cause | F1 of the valid class (a label that is not valid read as invalid), with precision, recall, accuracy, the number of valid items among the 150, per-class counts; bootstrap 95 percent interval (10,000 resamples, seed `20261108`, percentile) | GPT-4 F1 29.08; GPT-3.5 21.69; RoBERTa MNLI 22.79 (the D-S73 reference line); Random 20.38 |

No Shimmer or B1 figure of Shimmer's own exists for either set (plan section 6: "none").

## (d) Status of the cloud arm: a reference column, no target, no result word

- The cloud arm has **no target and no good-result definition**. It is a labelled reference column
  shown beside the published figures above. It enters no `compare` and no `decide`, no McNemar test, no
  Holm family and no claim about Shimmer.
- The report states the cloud figures and the published figures in separate columns and says nothing
  about one being above, below, better or worse than the other. Its label reads: "Reference: a paid
  cloud model on the causal probe's sealed prompts. Not Shimmer's performance." (the runner's `LABEL`).
- The plan's section 5 primaries (Shimmer way against B1) are not run and not registered as a result
  by this file. If the local arms are run later, it is a separate decision, on the same drawn items, and
  the rule is stated in words as "the test's p is at most 0.05 and the Shimmer way is right on more
  items: yes or no" and "the interval's low end is above zero: yes or no".

## (e) Code and file identities (git blob ids at c2fa5a5d; this registration adds only this file)

The code files are identical in c2fa5a5d and in the commit that adds this file. The 35 files of the plan's
section 9 table were re-hashed at c2fa5a5d (LF folded): every SHA-256 equals the plan's table, so
role B's section 0 check holds with that table unchanged. The files this registration depends on:

| File | Git blob id | SHA-256 (LF) |
|---|---|---|
| `benchmark/baselines/causal_probe_cloud.py` | 62fa716e9cd145c5008647804f31f841f897f099 | b9d7f4d7c3b073e4b65e6a157a36039a397820b0b7274e5488bd1876522fd9a0 |
| `benchmark/baselines/causal_probe_cloud.json` | 729498161b42aa83b00f92d8d4689a5af6c2bc0e | 9be907516b890358d13fb801ad8963b9c0b7ce13076c1f0c3d1e0e941de48746 |
| `benchmark/baselines/causal_probe_cloud_budget.json` | c3743323bfb803249dd5645ce641c8aaf4764fb9 | 283a6ae93dbb28c894cffc5ea4eadee6d3f845cf8554ea7a153b6c7c609fa976 |
| `benchmark/baselines/causal_probe.py` | 5f988c4ee4b239b91b31d06196b67103a24a25f0 | 51f4a3d2a8eafbd6154cff30aba5dd1e7786fd58a8dd5e9d6c601629e5aeb76d |
| `benchmark/baselines/causal_probe_prompt.json` | 107a1023809a2ac1d4ed6ab287d417fc0e02da02 | 459e16e1394a972420141935efbb344d2f73afd3f76d2eb99d0011e7dbfe172d |
| `benchmark/baselines/b1_prompt.json` | aed1480a0f8e799d53b2f1da1cfc033aba717cb9 | 1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee |
| `benchmark/baselines/cloud_reference.py` | 3177ff946bc06f86dd52c5871b56e448eaade57c | 11a8ea21ecbb28dcbbafa9366b27445a5c04448919e241dca0336c27da865329 |
| `benchmark/baselines/cloud_reference_prices.json` | 6c3eb7abac33260523f4cbabe42665d624f30222 | d068009a44d410c17330af48527ef29d5e279d0f7a2d1dbc1bfc24beb8de1977 |
| `scripts/causal_engine.py` | 074764ae7210d299d860f1af15289cadf91ad218 | 0643ceab6091ebc166541a20eba2ea0c0a6ad66a1dc716f76e5afdb93b933129 |
| `benchmark/adapters/cladder/adapter.py` | fffc4fadeedecc7d3defd1653b0a3c73e4289d48 | 31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d |
| `benchmark/adapters/corr2cause/adapter.py` | 1458e54bbcd639e2c4eb0651506697a98bd7837d | 4006ef95e28c7028d6813b76b1668dfb3f188a5a60f5308d07bdc5989c41a9fa |
| `benchmark/adapters/common/compare.py` | 8e21df9c0e682b270941035bcb0e1ac87790d140 | ad6dc56ade199bb82d5e6f25615371fd2f70d018e380a4aea3af4ad38d127396 |

**Prompts files:** none exists today. Role B records the SHA-256 of each prompts file it builds (the
CLadder file, the Corr2Cause file and the 294-question cloud subset file) **before any reply exists**,
in its seal manifest and in `B_SIZES_CAUSAL.json`; role R checks the subset file against that value
before its first request. The values are not in this file because the files do not exist yet.

This file's own SHA-256 and the commit that holds it are recorded by the lead in DECISIONS (a file cannot
carry its own digest).

## (f) Cost, parts and caps

Operator limit: 20 USD of API spend for the two sets, in parts under 5 USD each; the rest of the two sets
is a later, separate decision.

- Model and prices as the declaration and price table hold (the registry's cloud reference seat, today
  `claude-opus-4-8`, resolved live, never typed; 5 and 25 USD per million tokens); temperature 0; allowance
  2,048 tokens per reply; no retry (`causal_probe_cloud.json`).
- Planning figures (plan section 7): about 0.0118 USD per prompt expected, so 294 prompts expect about
  3.5 USD; the worst case at the planning estimate is 0.060 USD for the largest prompt, so at most
  294 x 0.060 = 17.64 USD, below the 20 USD limit even if every reply ran to its allowance.
- The chunk rule binds: a pass's worst case must be at most 90 percent of its cap (`check_chunk`,
  D-400). With a cap of 4.99 USD the bound is 4.491 USD, and 74 x 0.060 = 4.44 USD fits (75 x 0.060 =
  4.50 does not), so a pass asks at most 74 prompts.

| Part | Prompts (file order) | Cap (USD) | `--chunk-prompts` | Worst case at 0.060 per prompt |
|---|---|---|---|---|
| 1 | 1 to 74 | 4.99 | 74 | 4.44 |
| 2 | 75 to 148 | 4.99 | 74 | 4.44 |
| 3 | 149 to 222 | 4.99 | 74 | 4.44 |
| 4 | 223 to 294 | 4.99 | 74 (72 remain) | 4.32 |
| Total | 294 | 19.96 | | 17.64 |

Each part is one pass of `causal_probe_cloud.py run` in the same output folder (resumable: a later part
asks only the prompts not yet answered, on the same resolved model and decoding settings), and each part
opens its own spend intent and close line in the shared store. A part may be asked again after a stop
(chunk, cap, provider error); every reply is kept. Where the real chunk rule on the real file allows a
different count, the runner's refusal decides and role R takes the next smaller count; the registered
caps and the 294 questions do not change.

Note for the lead: the runner reads `--total-usd` as the credit the whole shared store may reach, and
checks that a part's cap fits `total-usd` less every earlier closed spend and open cap in the store
(`causal_probe_cloud.run`, `check`). The 20 USD limit of this registration is held by the four caps of
4.99 USD and by the approval, not by that flag; the lead writes the flag's value (the store's spent
figure at the time, plus 20.00, not above the budget file's 61.69) into the request.

## (g) Who builds, who runs, who scores

- **Role B** builds the prompts files (H17: the lead holds no answer keys and no sealed prompts, and
  does not build them): download, checks, leakage proof, the two draws, the sub-draw, the two builds, the
  two full prompts files and the 294-question cloud subset file, with the hashes of (e). Request:
  `docs/loop/stages/drafts/REQUEST_ROLE_B_CAUSAL_PROMPTS.md`, in the main checkout.
- **Role R** runs the cloud arm on the subset file only, after the recorded approval of (f), and hands
  the pass folder to role C unread. Request: `docs/loop/stages/drafts/REQUEST_ROLE_R_CAUSAL_CLOUD.md`.
- **Role C** scores once (plan section 5, ROLE_C), reports the cloud column beside the published
  figures, and sends the lead only the builder-safe summary (aggregates, no item id, no reply). Its
  request is not part of this registration.
- The lead reads only counts, digests and role C's summary; no item, key or reply reaches it.
- Paid preconditions as the runner checks them: a FOR_SECKIN.md heading naming the run with the line
  "Seckin: evet (<time>)" beneath it, written by the supervisor for Seckin; the deprecations reading in the
  form "<url>, <YYYY-MM-DD>, not deprecated" taken that day; the key through `agent_wrapper.load_api_keys`;
  the output folder outside the repository; prices equal to the recorded row.

## (h) Limits, stated plainly

- The cloud model is one model (the registry's cloud reference seat), read through the bare B1 prompt
  once per question. It says nothing about Shimmer's own method, which is not run here.
- The published figures are on other subsets and, as the plan's section 6 records, other conditions:
  Corr2Cause's published F1 is on the paper's test split while this read is on the development
  split, and CLadder's figures are on the paper's own sample. The two columns are not like for like
  and no difference between them is a result.
- 144 CLadder questions give an interval of about plus or minus 8 points overall and wider by rung (48
  per rung) and by type (16 or 12 per type: counts only). 150 Corr2Cause questions hold the valid
  class at its natural rate, which no figure gives, so the F1 rests on a small, unforecast number of valid
  items and its interval is wide; role C reports that number and says so.
- The Corr2Cause test split is not read at all; its use as a once-read set remains available to a later
  decision. The CLadder file is consumed as a once-read reference by this registration (432 drawn, 144
  of them asked); a later read of more of its items is a separate decision and is stated as a second look,
  never as a fresh set.
- A cloud arm that stops short is reported as "incomplete: n of N"; the figures of a part-complete
  read are reported with their counts and no word of result.
- The subset file is a filtered copy of the full prompts files (the fields-form prompts removed, the
  count field rewritten); it is built by role B outside the repository and checked by the runner's own
  `load_prompts` (each prompt re-rendered from its template). Its filter script's SHA-256 is recorded
  beside its hash.
- Spend of the local arms, if they are run, is not inside the 20 USD of this registration.

## (i) Amendment of 2 December 2026 (D-1240): Corr2Cause's class read off the hypothesis

Written after role B reported the development file's column names (input, label) and input-only counts
(R2_3: no label read, no row seen by the lead), and before any draw.

- File. The Corr2Cause development file is data_v2/data_2class/dev.csv of the Edmond zip (D-1235), 2,263
  data rows (SHA-256 a9707b62...). It carries no `template` and no `num_variables` column. It is not the
  paper's development split as the paper sizes it: the paper gives 1,076 development rows (Table 3: by N =
  2 to 6, 6, 42, 72, 482, 474), this file 2,263 (6, 45, 360, 852, 1,000). It is read as "the v2 release's
  development file", and every figure on it is labelled so. Its 360 rows with N = 4 exceed the
  paper's N = 4 development and test rows together (72 + 72 of 720), so unless v2 regenerated the data it
  holds items the paper placed in train or test; overlap with the test file is not checked, since that
  file stays unopened.
- Class. By the plan's section 2.2 rule the class is read off the hypothesis by the paper's Table 2
  templates, not from a release column. Five forms are distinct in text; Is-Parent and Is-Child share one
  form ("X directly causes Y") and the file names the earlier letter first in about half of the rows of
  every form, so the two cannot be told apart. They form one stratum, direct. Strata: direct 753, ancestor
  370, descendant 384, collider 378, confounder 378; no row matched no form or several.
- How the adapter reads it. A derivation script (role B, outside the repository, SHA-256 recorded in
  B_SIZES_CAUSAL.json and CAUSAL_MANIFEST.json) writes a copy of the file, rows and order unchanged, with
  `input` and `label` copied unread and two columns added: `template` (direct as `parent`, ancestor as
  `non-parent ancestor`, descendant as `non-child descendant`, collider as `has_collider`, confounder as
  `has_confounder`) and `num_variables` (N from the premise's opening line). The adapter, unchanged
  (SHA-256 as in (e)), reads that copy for the leakage proof, the draw and the build. The item id is the
  zero-based row position, the same in both files. The label `parent` is read as "direct (parent or
  child)" in every report.
- Sizes. Draw: 50 per stratum, 250 (the adapter's rule unchanged; a stratum short after leakage
  exclusions gives all of its items). Cloud sub-draw: 30 per stratum, 150 (section (b)'s rule, k
  changed from 25 per class). The 294 questions, the file order (five strata cycled), the four parts,
  their caps and worst cases are unchanged. Section (b)'s Corr2Cause row reads "250 | 50 per stratum
  (direct, ancestor, descendant, collider, confounder)"; (c) reads "150 of 250".
- Comparison. The published Corr2Cause figures are on the paper's test split with six classes; this read
  is on a larger development file with five strata. Section (h) holds: the columns are not like for like.
  Overall figures are reported as drawn and reweighted to the file's stratum mix.

## Amendment of 2 December 2026, 23:50 +0300 (D-1247, by reference)

The Shimmer arm (E and QS) waits for the new Shimmer fix (D-1245); B1 and the cloud arm go on as planned. Full text, in force: docs/loop/stages/drafts/CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md, SHA-256 fbf54ca3607695125976b2f2a82ebc89df9db50171aa15278be7827bc730bbe2. Written before any causal result; two Opus checks.

## (k) Note of 3 December 2026 (D-1262): counts as drawn

Written before any reply or figure. The Corr2Cause development file holds no child-class record, so role B drew 250
(five strata of 50) and the cloud subset is 269 questions (CLadder 144, Corr2Cause 125, 25 per stratum), not 294.
D-1262: these counts stand and this registration's sizes read "up to": wherever it says 294 questions, read 269, and
150 Corr2Cause questions read 125. Nothing else changes.
