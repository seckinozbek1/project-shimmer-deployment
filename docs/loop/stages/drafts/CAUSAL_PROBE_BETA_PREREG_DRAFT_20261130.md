# Causal probe in v1.0-beta: pre-registration DRAFT (30 November 2026)

Draft for the lead. Nothing here is registered, sealed or run. Written on `lane/causal-beta` (tip
7e3fce3c, on the beta freeze 4b9082c2) from `docs/loop/stages/CAUSAL_PROBE_PLAN.md` (the plan, D-S78),
`CAUSAL_PROBE_ROLE_R.md`, `CAUSAL_PROBE_ROLE_B.md`, `CAUSAL_PROBE_LEAKAGE.md`,
`benchmark/baselines/causal_probe_cloud.py` and its budget file. No item of either set was read,
and no call was made. No result word ("passed", "met", "beat") is used for any outcome.

Scope from the operator (30 Nov 2026 12:23 and 12:28): the CLadder and Corr2Cause measurements are
in v1.0-beta; API limit 20 USD for the two, in parts under 5 USD each.

## (a) Which split is read

The plan names no development or validation split for either set, and it names no test split for
CLadder.

- CLadder v1 (`cladder-v1-balanced.json`, MIT repository zip): the plan says "no train or test split
  exists; the whole set is the evaluation set" (plan section 1). The draw is from the whole file.
  There is therefore no development/validation portion to iterate on.
- Corr2Cause: the plan reads the TEST split inside the Edmond zip (1,162 items in the paper; role B
  records its count). The train split is never touched (plan section 1, 2.2). This is a TEST split
  read, and the plan reads it once (plan section 0, 5). **Under the project rule "test set read once"
  this draft keeps the Corr2Cause test split unread until the registration is committed, and flags
  the conflict with "development or validation only" in (h) question 1.**
- Both are scored once, by role C; no iteration on these items (plan section 0).

## (b) Item counts

- CLadder: 432 items, 144 per rung (rung 1: correlation, marginal, exp_away, 48 each; rung 2: ate,
  backadj, collider_bias, 48 each; rung 3: ett, nde, nie, det-counterfactual, 36 each). Plan 2.1.
- Corr2Cause: 300 items, 50 per relation class (Is-Parent, Is-Child, Is-Ancestor, Is-Descendant,
  Has-Confounder, Has-Collider), natural valid/invalid mix kept. Plan 2.2.
- Draw: seed `20261108`, adapters' `draw` (plan 2.4). Cloud-arm prompts: 432 + 300 = 732 per prompt
  form; the plan's cloud arm covers B1 and fields forms, 1,464 prompts in all.

## (c) Measure per set, and earlier figure on the same measure

| Set | Measure | Earlier figure on the same measure |
|---|---|---|
| CLadder | Accuracy overall (refusal or undecided counts wrong), with rung and query-type breakdown, Wilson 95 percent | Published only, not like for like (plan section 6): GPT-4 64.28 overall (rungs 53.94, 81.87, 63.11); GPT-4 + CausalCoT 66.64; GPT-3.5 61.71; Random 49.27. Nearest open 7B bare: Caliper Table 1 (rungs 48.8, 61.8, 56.8 for Qwen2.5-7B, another subset). No Shimmer or B1 run exists in DECISIONS or the plan: "none". D-S73 draws no CLadder reference line (no sizes stated). |
| Corr2Cause | F1 of the valid class (non-valid read as invalid), with precision, recall, accuracy, bootstrap 95 percent | Published only: GPT-4 F1 29.08; GPT-3.5 21.69; RoBERTa MNLI 22.79 (the D-S73 reference line, DECISIONS); Random 20.38. No Shimmer or B1 run: "none". |

Arms: B1 (bare model), the Shimmer way (fields filled by the model, answer by Python), and the
cloud reference (this draft's paid arm). Cloud replies are judged by the same `judge` and scorer and
"enter no `compare` or `decide`" (plan 4.3): the cloud arm is a labelled reference column.

## (d) Target and definition of a good result, as the plan states them

The plan states one primary per set, and the rule (plan section 5). These are the plan's words, not new
targets. Both are about the Shimmer way against B1, the LOCAL arms, not about the cloud arm.

- CLadder: overall accuracy, Shimmer way against B1 on the same 432 items, exact two-sided McNemar at
  alpha 0.05. Stated rule: "met when the Shimmer way is right on more items and p is at most 0.05;
  otherwise not."
- Corr2Cause: F1 of valid, Shimmer way minus B1 on the same 300 items, paired bootstrap 95 percent
  interval (10,000 resamples, seed 20261108). Stated rule: "met when the interval's low end is above
  zero; otherwise not."
- A partial comparison is refused: both arms must hold every drawn item or no verdict is written.
- Secondary family (Holm): CLadder per-rung exact McNemar (3), Corr2Cause exact McNemar.

**The plan has NO target for the cloud arm.** For the paid (cloud) measurement the good-result
definition is TO_DECIDE (lead). Options: (1) none: the cloud arm is a labelled reference column only,
as plan 4.3 states, and no result word is attached; (2) a descriptive line against the plan's published
rows (for example, the cloud arm's accuracy against GPT-4's 64.28 as a labelled reference, no win or
loss); (3) a registered numeric target for cloud accuracy/F1, which the plan does not contain and which
would be new. Recommendation: option 1 or 2. Note the plan's rule wording uses "met"; the operator's
rule forbids that word for a result, so the registration should restate it as "the interval's low end is
above zero: yes or no".

## (e) Code hashes (git blob ids at 7e3fce3c)

| File | Blob id |
|---|---|
| `benchmark/baselines/causal_probe_cloud.py` | 62fa716e9cd145c5008647804f31f841f897f099 |
| `benchmark/baselines/causal_probe.py` | 5f988c4ee4b239b91b31d06196b67103a24a25f0 |
| `scripts/causal_engine.py` | 074764ae7210d299d860f1af15289cadf91ad218 |
| `benchmark/baselines/causal_probe_prompt.json` | 107a1023809a2ac1d4ed6ab287d417fc0e02da02 |
| `benchmark/baselines/causal_probe_cloud_budget.json` | c3743323bfb803249dd5645ce641c8aaf4764fb9 |
| `benchmark/baselines/causal_probe_cloud.json` (declaration, extra) | 729498161b42aa83b00f92d8d4689a5af6c2bc0e |

The set hash is not available: the prompts file does not exist yet (see (g)). The registration must add
the SHA-256 of each sealed prompts file (and of role B's manifest) before any run. Note that the plan's
section 9 table gives SHA-256 values (CRLF folded) at an earlier commit; the tip here may differ, so
`scripts/causal_probe_checks.py` must be re-run by the lead to refresh that table before registering.

## (f) Cost plan

Operator limit: 20 USD total, each part under 5 USD.

- Plan estimates (section 7): 1,464 prompts (both sets, both prompt forms) expected 17.2 USD
  (input 8.0 + output 9.2), about 0.0118 USD per prompt; worst case at the 2,048 allowance 83.0 USD,
  about 0.057 USD per prompt (largest prompt about 0.060). At 512 allowance the worst case is 26.7 USD
  (about 0.0182 per prompt; largest about 0.022); expected stays 17.2.
- Expected cost fits 20 USD for ALL 1,464 prompts (17.2 USD, 86 percent of the limit, little room
  for the estimate being low). Four parts of at most 366 prompts each would cost about 4.3 USD expected.
- The runner's chunk rule binds harder than the expected cost: a part's worst case must be at most 90
  percent of its cap (`check_chunk`, D-400). With a cap just under 5 USD (say 4.99) a part's worst case
  may be 4.49 USD, so at the 2,048 allowance about 75 to 79 prompts per part (4.49 / 0.057 to 0.060), and
  at most 4 parts inside 20 USD: about 300 prompts. At the 512 allowance about 205 to 245 prompts per
  part, 4 parts: about 820 to 980 prompts. Neither covers all 1,464. (Figures computed here from the
  plan's per-prompt numbers; the real chunk limit comes from `chunk_worst` on the actual prompts file.)
- Therefore the options for the lead (also in (h)): (A) keep 2,048 and run the cloud arm on a subset
  that fits, for example the cloud arm on the fields form only or on one set; the plan forbids a partial
  comparison but the cloud arm enters no comparison, and it would be reported "incomplete: n of N";
  (B) change the allowance to 512 (the plan's D-398 option): needs a declaration change, so a re-freeze
  and a third factor in the factor record; (C) raise the per-part cap above 5 USD or the 90 percent
  margin: needs the operator; (D) run the B1 prompt form only (732 prompts, about 8.6 USD expected) in
  parts of about 3 USD, accepting the worst-case rule per part as in (A).
- Parts and ledger: each part is one run chain under the one approval heading; spend counts against
  the shared store; the ceiling file's 61.69 USD stays untouched, `--total-usd 20` is below it.
  Recommended parts if the option fits: 4 parts, cap 4.99 USD each (the run's sum stays under 20).

## (g) What the cloud arm needs

- Input: a sealed prompts file per set (`replay_prompts.json`, schema of `causal_probe.py build`,
  with each prompt's `max_new_tokens` equal to the declaration's 2,048), plus the cloud declaration and
  budget. Earlier records say it runs on role B's sealed prompts files in `_xfer\B_to_R\`, run by role R
  (plan 4.3, ROLE_R).
- Who builds it: role B (download, draw, build, seal; keys to `_xfer\B_to_C\`). The plan forbids
  builder-side agents, the lead included, from holding the prompts before the read (H17, D-360), so the
  lead must NOT build them. Whether role B / role R can still be used in the beta (the lead's
  decision) is question 3.
- Exists already? No real prompts file anywhere in the repository. Greps of `benchmark/`,
  `docs/loop/stages` and `output/` on this branch found only code that reads `replay_prompts` and
  `output/causal_cloud_check/` (a stand-in proof folder: `audit/`, `cloud_pass.json`,
  `replay_measurement.json`). `output/cloud_reference/` in the main checkout was not searched deeply
  (role and private folders were not opened); the lead should confirm there is none.
- Preconditions the runner checks: a FOR_SECKIN.md heading naming the run, with a line beneath it
  reading exactly "Seckin: evet (<time>)" (`check_approval`); a deprecations reading in the form
  "<url>, <YYYY-MM-DD>, not deprecated" taken that day; the key from `agent_wrapper.load_api_keys`; the
  output folder outside the repository; prices equal to the recorded row (claude-opus-4-8 at 5 and 25
  USD per million, as the price table holds).
- Command for one part (from the frozen tag, `py -3.12 -I`):

      py -3.12 -I benchmark/baselines/causal_probe_cloud.py run --prompts <set prompts file> --out <folder outside repo>/cloud_<set> --cap-usd 4.99 --total-usd 20 --input-per-mtok 5 --output-per-mtok 25 --prices-source "https://platform.claude.com/docs/en/about-claude/pricing, 2026-11-09" --deprecation-checked "<url>, <date>, not deprecated" --seckin-approved "<FOR_SECKIN heading time>" --chunk-prompts <n, from the chunk rule in (f)>

  A later part is the same command in the same folder (resumable; only unanswered prompts are asked).
  The prices-source text must name the recorded page; the lead should check it against
  `benchmark/baselines/cloud_reference_prices.json`.

## (h) Open questions for the lead

1. Splits: the plan reads the whole CLadder file and Corr2Cause's TEST split once. The operator's rule
   says development or validation only for iteration and "test read once". Does the registration
   accept a read-once test measurement (no iteration, as the plan says), or does it need a
   development/validation draw first (this would change the item counts and the freeze)?
2. Cloud good-result definition: option 1, 2 or 3 in (d)?
3. Who builds the prompts: role B and role R are the plan's route (H17). Are they available, or does
   the beta waive H17 for the lead (this loses the builder-blind property)?
4. The 20 USD limit versus the chunk rule: which of options A to D in (f)? Re-freezing for a 512
   allowance would change the hashes in (e).
5. Local arms (B1 and the Shimmer way on rented machines) are not in the 20 USD API limit (plan 12.33
   USD on the A10); does the operator's limit cover them, or is it API only?
6. The plan's Corr2Cause primary power: a 14-point F1 gain is detected in 49 percent of simulated sets
   (plan 2.3). Register that statement with it?
7. The plan's section 9 SHA-256 table and the controller binding: the beta freeze 4b9082c2 may require a
   re-seal and a re-run of the plan's checks 818 and 819 before registration.
8. Plan wording uses "met"; restate per the operator's rule (see (d)).
