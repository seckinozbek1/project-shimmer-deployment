# Shimmer+LoRA inside Shimmer, step 1: pre-registration (FINAL, 2 December 2026)

Status: FINAL (2026-12-02, lead, D-1148; the PENDING_ROLE_B fields filled from role B, the paired scorer committed in 8e045b79, the rule 21 addendum below). Was DRAFT. Written 2026-12-02 11:30 +0300 by a lead helper from the approved plan
docs/loop/stages/drafts/ADAPTER_IN_SHIMMER_PLAN_20261202.md (sections 1 to 9; step 1 only). Development material only.
Nothing launched, spent or read for this text: no reply of step 1 exists, no interim score was opened. It becomes
FINAL when the two PENDING_ROLE_B fields and the OPEN item of section 5 are filled and its SHA-256 and commit are
written into DECISIONS together with the forecast line (D-1137 item 4) and the read time, before the first launch.

## 1. The question

Does the supervised LoRA adapter of 1 December (SFT, a2-20261201/adapter_sft, adapter_model.safetensors SHA-256
1abb661ce98f0895c636735de03ae3069ba2cf98707ebd54d55c0c8f69a34ec3, adapter_config.json SHA-256
adabe2131132339811be1b4cb83db8e09fef1ca4be806da208b68a2181c5f502), loaded inside Shimmer, do at least as well as
plain Shimmer on table statements it was not trained on? Step 1 answers this on tables only; "no loss elsewhere"
is step 2 and is not part of this pre-registration.

Known before this step (development data):

- Outside Shimmer, in the training harness, on the 247 SEM-TAB statements of the development slice: adapter
  0.8583 [0.8112, 0.9012] accuracy against plain Shimmer 0.7895 [0.7375, 0.8377]; paired difference interval
  [0.0165, 0.1245] (results/a2-20261201/DEV_TABLE.json).
- Inside Shimmer (commit 3f9b5c67, light path, run light-20261201T213751-3f9b5c67): 5 tables, 29 statements, 23
  correct against plain Shimmer 22 on the same 29. The adapter loads and runs; the sample decides nothing
  (DECISIONS, Result 2026-12-01 23:13).

## 2. Where the adapter applies

- The loader (scripts/adapter_lora.py at d4e030a03c745eba4bce0f6570522eeae44a899c) wraps a model only when its id
  equals the adapter's base, unsloth/phi-4-bnb-4bit, the model of the local_auditor agents (the judge side of
  document and table review).
- The negotiation advice form loads no group on that model (NEG_DEV_ATTEMPT3_PREREG section A3: "Shimmer+LoRA:
  declared and not run"). The adapter cannot move rule 2's main measure; there Shimmer+LoRA equals plain Shimmer
  by construction.
- It was trained almost only on table statements (2,400 of 2,509 training rows are SEM-TAB). SEM-TAB-FACTS is a
  side measure under rule 2: no main claim can rest on this result.
- It touches Shimmer's document review (the same agents judge passages); that check is step 2.

## 3. What the adapter was trained on, and what is scored

From external/s05/ADAPTER_LORA_20261201/data_v2 (manifest.json; builder tools/adapter_lora/build_dev_data.py,
builder SHA-256 f6fb92ede66cd86e0077e7a812b504a17faa7717f3b91ec84c07bc5c6e6b4f92, split by whole unit with a fixed
seed; eval.jsonl SHA-256 ad3113cbc144aaa92c6899fc94e701624ff137875fc0eede4667e2f92a96e68d; contamination.json
eeb8737b7e7064e6421e2ad3f3717edd16f0fbd114809c498a4cc0d0a9bd0d76):

| Part | Units | Rows | SEM-TAB | ContraDoc | SciTab | Use |
|---|---|---|---|---|---|---|
| sft.jsonl | 306 | 2,509 | 2,400 | 71 | 38 | trained on (the candidate adapter) |
| grpo.jsonl | 166 | 1,415 | 1,318 | 47 | 50 | training pool of the second adapter; treated as trained on |
| eval.jsonl | 38 | 266 | 247 | 12 | 7 | never trained on; the development slice |

- Never scored as unseen: any SEM-TAB manual-train article, ContraDoc document or SciTab paper in sft.jsonl or
  grpo.jsonl.
- The NEWPOOLS sets, the three beta validation sets, the freeze ids and the negotiation prompt texts were excluded
  from training (contamination.json); they are read sets with their own one-look rules and are not used here.
- The development slice is unseen by training but not untouched: it chose SFT over the second adapter, and 29 of
  its statements were read in the smoke. Every figure from it is "development, selection seen", never a held-out
  claim.

Items of step 1 (staged as external/s05/ADAPTER_LORA_20261201/shimmer_staged_v2, 68 items, index.json SHA-256
f82a6ed64004fae00ccd0acdc14b4087a31f4eeb916202bb7789c205c90602c1):

- The headline item list: external/s05/ADAPTER_LORA_20261201/step1_items.json, SHA-256
  883afbc7a52d22600ec5a58b66532894b83f075528e9da506a20231e78fa2012 (1,869 bytes; the folder is gitignored, so the
  file is filed there and pinned here by digest). Rule: every SEM-TAB item of the staged index except the 5 smoke
  items (adev_002, 003, 008, 009, 011), in item id order. 47 tables, 218 statements, 23 articles (the 24 articles
  of the plan are over all 247 statements; the 218 fall in 23).
- The 47 ids: adev_004, 005, 006, 010, 012, 013, 014, 015, 017, 018, 019, 023, 024, 025, 026, 027, 028, 029, 030,
  031, 032, 033, 035, 038, 039, 040, 041, 043, 044, 045, 046, 050, 051, 052, 053, 054, 055, 056, 057, 059, 060,
  061, 063, 064, 065, 066, 067.
- Chunks, dealt in turn in id order over 3 machines (in the same file): m1 adev_004, 010, 014, 018, 024, 027, 030,
  033, 039, 043, 046, 052, 055, 059, 063, 066 (16); m2 adev_005, 012, 015, 019, 025, 028, 031, 035, 040, 044, 050,
  053, 056, 060, 064, 067 (16); m3 adev_006, 013, 017, 023, 026, 029, 032, 038, 041, 045, 051, 054, 057, 061, 065
  (15).
- Not in step 1: the 5 smoke tables (29 statements; already read, own line "read before the bar"), the 12
  ContraDoc documents and the 4 SciTab tables (step 2).

## 4. Arms

| Arm | Code | State |
|---|---|---|
| (a) plain Shimmer, headline comparator | e9cccd287d64a628b7b1bc546bc901fdcb00941c (tag v1.0-beta-freeze-2), light path | recorded on all 68 items (shimmer_b3_g0 to g3; b3_read_v2_score.json SHA-256 2a44467025cb80b084893f0ac5e1139dcb8c1c4dac52e69c83cf44fb719d923f, labels b3_read_v2/b3_replies.jsonl d0936ab25b7be62b23301cd36bf630a5209184fef6016fc0133296ba0faaf075). Not rerun. |
| (L) Shimmer+LoRA, named second system (rule 11) | 3f9b5c67068d1767510899b05cf072f0d6777719 = e9cccd28 plus the loader d4e030a0 and the switch (config/adapter_lora.json enabled true); diff e9cccd28..3f9b5c67 is 5 files (config/adapter_lora.json, scripts/adapter_lora.py, scripts/agent_wrapper.py, scripts/execution_topology.py, tools/adapter_lora_load_checks.py) | recorded on 5 items (smoke); 47 run in step 1 |
| (b) B1 | not in step 1 | step 2 |

- Rule 11: Shimmer+LoRA is the named second system; plain Shimmer is reported beside it in every table, as the
  headline.
- Same pin, weights, engine and decoding for (a) and (L); only the commit differs. Pin
  external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json SHA-256 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3,
  install lock external/s05/LIGHT_RUN/install.lock SHA-256
  2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38 (both equal to the smoke's pin.json and
  install.lock and to its provenance pin_sha256 and install_lock_sha256). If plain Shimmer moves to a successor
  commit, the adapter commit is rebuilt on it and both arms are run again on the same items.
- Adapter on the persistent file system: /home/ubuntu/shimmer-filesystem/work/adapter_lora_20261201/a2-20261201/adapter_sft,
  file hashes as in section 1 (config/adapter_lora.json at 3f9b5c67 and results/a2-20261201/ADAPTER_MANIFEST.json,
  written on the file system by tools/adapter_lora/setup_remote.sh at the end of training, agree). The loader
  refuses any other bytes.
- Plain Shimmer items that ended with integrity not passed stay as recorded and count wrong at full coverage
  (headline items among them: adev_006, 014, 035, 054). The same rule holds for (L). A machine fault (failure
  before any model call) is rerun once under rule 13 and read on its own line.

## 5. The bar, written before any number

Measures on the 218 headline statements, per arm: full-coverage accuracy and two-class macro-F1 (supports,
refutes; an abstention, an empty, unreadable or failed answer counts wrong), coverage beside each.

Scorers, pinned:

| File | SHA-256 | Commit |
|---|---|---|
| tools/adapter_lora/b3_read.py | 26a44abd39053f4359f960d1cb4967088ae81ed3200e287ae90460b8db2e6f3a | ad4909c25663927f7b6d3d27e17718c1ff2b248d (first commit; bytes as used for b3_read_v2 and the smoke) |
| tools/adapter_lora/score_dev.py | ce70912cf93ca043fd6fb241e01b5c22a74736a0b537a58adf8a9711e9d27b11 | ad4909c25663927f7b6d3d27e17718c1ff2b248d |
| tools/adapter_lora/headline_rows.py | 29bc49386a2b5f9d3cfe54c8b4499fd72519fba4ad2dc8c2fc752539992ec126 | 9185dfe00f24f4f51a4296ef737a491d5900a599 (keeps the 218 rows of step1_items.json; scores them through score_dev) |

Per-arm intervals are score_dev's own: 95 percent percentile bootstrap, cluster = table document, 2000 draws, seed
20261109 (built into score_dev.py, the method of the recorded 247-statement lines).

Paired difference (L) minus (a), accuracy and macro-F1: 95 percent paired bootstrap clustered by article (the 23
articles of the 218 statements, field `unit` of eval.jsonl), 10000 draws, seed 20261202, fixed now, before any
step 1 reply exists.

CLOSED by 8e045b79 (was OPEN, blocked the launch): the pinned scripts do not compute this paired difference. score_dev.py `--base` gives
only an accuracy difference, clustered by table, seed 20261109, and no macro-F1 difference. A small paired scorer
(article clusters, both measures, seed 20261202, 10000 draws, fixture-checked) must be committed and its SHA-256
and commit written into this table before the launch; otherwise this section is amended to score_dev's table
clusters before the launch, never after a reply is seen.

Paired scorer, committed (closes the scorer part of the OPEN item; the item stays OPEN in the header until the
FINAL marking):

| File | SHA-256 | Commit |
|---|---|---|
| tools/adapter_lora/paired_dev.py | 68cce50c8a914876eb55f899f17951416c3688c7e9d3229ca40373d15d173885 | the commit that adds it and this table (8e045b79 on the lead branch (efaddf77 on its helper branch)) |
| tools/adapter_lora/paired_dev_checks.py | 79e20f4cd684ab2af712e5b76367d08607b248ed804ccefb5eba30319b630f8d | same commit; fixture checks PASS, each guard neutralised fails and restored passes |

paired_dev.py reads both arms' score_dev judged rows (headline_rows.py `--score-out` files, the 218 headline
statements), refuses (exit 2) unless the two id sets and golds are equal, scores full coverage (abstain, empty,
unreadable, failed count wrong) accuracy and two-class macro-F1 and coverage per arm, and gives (L) minus (a) for
both measures with 95 percent percentile intervals from a paired cluster bootstrap over articles (field `unit`
of eval.jsonl, `--articles-from-eval`): seed 20261202, 10000 draws (its defaults), the same resampled articles
for both arms in every draw. Command: `py -3.12 -X utf8 tools/adapter_lora/paired_dev.py --arm-a A_SCORE.json
--arm-l L_SCORE.json --articles-from-eval eval.jsonl --out PAIRED.json`.

Lines written beside every figure (rules 12 and 19):

| Measure | Line | Interval |
|---|---|---|
| SEM-TAB accuracy, plain Shimmer, 247 statements | 0.7895 (195 of 247) | [0.7375, 0.8377] |
| SEM-TAB macro-F1, plain Shimmer, 247 statements | 0.8046 | [0.7525, 0.8516] |
| SEM-TAB accuracy and macro-F1, plain Shimmer, the 218 headline statements | accuracy 0.7936 (173 of 218), macro-F1 0.8081, coverage 0.9587 (role B, REQ-ADAPTER-LINES-20261202) | accuracy [0.7385, 0.845], macro-F1 [0.7518, 0.8594] (table clusters, 2000 draws, seed 20261109, as the pinned score_dev.py) |
| SEM-TAB alpha line | no alpha SEM-TAB figure exists (role B, REQ-ADAPTER-LINES-20261202: the alpha records hold ContraDoc and SciTab only) | none |
| ContraDoc alpha line | 0.875 | from the alpha record, 8 items |
| SciTab alpha line | 0.846 answered, 0.733 full coverage | from the alpha record, 15 items |
| Beta semtab_b30 (three-class, not comparable, shown for context only) | Shimmer no figure; B1 0.7772 | [0.6963, 0.8458] |

Both PENDING_ROLE_B fields come from role B's hand-back of REQ-ADAPTER-LINES-20261202
(_xfer\B_to_lead_dev\ADAPTER_LINES\ADAPTER_LINES_RESULT.md), by script, before the launch.

Outcome words, fixed now (plan section 5, verbatim):

1. "Run not valid": fewer than 95 percent of (L) items end exit 0 with integrity passed, or any reply record
   lacks the adapter identity (folder and both file hashes). No score is written.
2. "Not enough": on the 218 headline statements the difference in accuracy or in macro-F1 is below 0, or the
   lower end of either interval is below minus 0.03 (the 3 point margin of NEWPOOLS section 5), or (L) is below
   the SEM-TAB alpha line where one exists. The adapter stays out; the lesson goes to its issue.
3. "Candidate on tables": both differences at or above 0 and both lower ends at or above minus 0.03. "Better
   than plain Shimmer" is said only when the lower end is above 0. With 218 statements in 24 articles a paired
   difference under about 5 points cannot be seen; that sentence stands beside the table.
4. "Enters the beta" needs all of: outcome 3; step 2 done with (L) not below plain Shimmer in correct count on
   the 12 ContraDoc documents and the 7 SciTab claims; the B1 line beside; every reported measure at or above
   its alpha line where one exists (rule 19), worded with the intervals; the negotiation arms shown unchanged
   (same digests with and without the switch). Entry is then a new decision line, a re-seal (a sealed bundle
   picks the adapter up only at its next seal) and a held-out read under its own pre-registration. Nothing in
   this plan reads a held-out set.

No result is called passed, met or beaten. Plain Shimmer is the headline in every table; (L) stands beside it
under its name. (Outcome 3's sentence quotes the plan's "24 articles"; the 218 headline statements fall in 23.)

Lines also reported: the 5 smoke tables, 29 statements, on their own line "read before the bar"; an all-52 line
(218 plus 29) beside it.

## 6. Machines, chunks and time (light path, A10 at 1.29 USD an hour)

Measured on 1 December: plain Shimmer on this slice, mean 167 s a SEM-TAB item (max 354); adapter smoke, 5
SEM-TAB tables: 1,041 item seconds (mean 208 s, against 158 s for plain on the same five), remote 1,527 s, total
2,033 s, so setup on the machine about 490 s and launch, activation and termination about 500 s.

Step 1: three light_run.py run launches, 65 s apart, through docs/loop/private/role_starts/start_adapter_step1.cmd:
`--commit 3f9b5c67068d1767510899b05cf072f0d6777719 --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json
--install-lock external/s05/LIGHT_RUN/install.lock --staged external/s05/ADAPTER_LORA_20261201/shimmer_staged_v2
--items <chunk> --arms B3 --types gpu_1x_a10 --purpose adapter-step1-mN --hold-minutes 85 --run-minutes 75
--item-minutes 20 --out external/s05/ADAPTER_LORA_20261201/shimmer_adapter_step1`, logs in
output/light_runs/ADAPTER_STEP1_logs. Per machine: 490 + 16 x 208 = about 3,820 s remote, about 4,320 s (72
minutes) billed. Item limit 20 minutes as in the smoke (item_timeout_seconds 1200).

Read time: T0 plus 100 minutes, where T0 is the first launch's time; the planned T0 and the read time are written
in DECISIONS before the first launch and never moved (lesson of D-1138: set from measured chunk times). Items
unfinished then keep running and are read on their own line (rule 13). This is above rule 14's 20 minute target
for the arms; the cause is money (more machines repeat the 16 minute fixed cost), and it goes to the status table
as such.

## 7. Cost forecast and cap

| Step | What | Machines | Forecast USD | Guard forecast | Cap USD |
|---|---|---|---|---|---|
| 1 | (L) on the 47 unread SEM-TAB tables | 3 | 4.65 | 7.13 (3 x 85 hold minutes x 1.29 USD an hour x 1.3) | 7.50 |

- Money at D-1137: 42.38 USD left under the 700 USD limit, 13 to 19 USD planned ahead of this item, 10 USD held
  back. Step 1 fits (about 4.65). Step 2 runs only if step 1 reads "candidate on tables" and the reaper's
  reading then leaves its cap plus the 10 USD reserve.
- The forecast line (step, machines, 4.65 forecast, 7.50 cap) is written into DECISIONS before the launch, as
  D-1137 item 4 requires. No API spend: there is no cloud arm on this slice.

## 8. Who scores

- Role B, by script, as items finish (rule 15): tools/adapter_lora/b3_read.py with score_dev.py (pinned in section
  5) labels each (L) run with the benchmark adapter's own B3 labeller into one accumulating file; the 218 headline
  rows are kept by headline_rows.py with step1_items.json; the paired difference by tools/adapter_lora/paired_dev.py (section 5).
  The table at the read time comes from it in one command. The labels are the slice's public development labels in
  eval.jsonl; no key folder is used.
- The lead does not open replies or interim scores before the read time and takes figures only from role B's
  hand-back. Result and lesson go to the adapter's issue (rule 7) and one Bilgi line.

## 9. If money is short

Step 1 alone answers the question that matters next: does the table gain seen outside Shimmer survive inside it.
Forecast 4.65 USD, cap 7.50 USD. It can end as "not enough" (the adapter track closes with no further spend) or
"candidate on tables" (step 2 is then worth its 6.85 USD). It cannot by itself put the adapter into the beta, and
it says nothing about the negotiation work.

## Before the launch (records checked 2 December, no machine)

- Adapter folder hashes: config/adapter_lora.json at 3f9b5c67 (`git show 3f9b5c67:config/adapter_lora.json`)
  declares adapter_dir /home/ubuntu/shimmer-filesystem/work/adapter_lora_20261201/a2-20261201/adapter_sft with
  adapter_model.safetensors 1abb661c...a34ec3 and adapter_config.json adabe213...c5f502; the manifest written on
  the persistent file system at training end (external/s05/ADAPTER_LORA_20261201/results/a2-20261201/ADAPTER_MANIFEST.json,
  entries adapter_sft/...) has the same two values; equal to the plan's 1abb661c...a34ec3. The file system itself
  was not listed (no machine).
- Commit of the smoke: 3f9b5c67068d1767510899b05cf072f0d6777719 in the smoke's plan.json, light_run_summary.json
  and results/provenance.json (external/s05/ADAPTER_LORA_20261201/shimmer_adapter_smoke1/light-20261201T213751-3f9b5c67/);
  light_run.py refuses a run whose code fails the pin's decoding check before any launch, and the smoke ran (all
  stages ok, 5 of 5 items exit 0, integrity passed, results/status.json and run_results.json). Its provenance
  decoding_policy: local_auditor 49199195..., local_producer 51da77c9..., qwen_local a51a93f0....
- Still to do before the launch: the two PENDING_ROLE_B fields; the OPEN item's FINAL marking (paired scorer committed,
  section 5); the DECISIONS forecast and
  read-time lines; the issue update.

## Addendum A1 (2 December 2026, before any step 1 reply exists): rules 20 and 21

- Every arm gets its figures whatever any gate says; a gate result (for example fewer than 95 percent of items valid, outcome word 1) is stated in one line beside the figures, never in place of them (rule 20, D-1143). Outcome word 1 "run not valid" therefore no longer withholds the score: the score is written and the line "gate: run not valid (<count>)" stands beside it.
- Beside the accuracy and macro-F1 of section 5, each arm reports rule 21's figures from benchmark/baselines/budgeted_score.py (D-1146): budgeted accuracy with a 5 percent abstention budget, coverage, selective accuracy, escalation rate, strict accuracy, effective reliability and the format-failure rate, plus model-plus-human with the gold label marked "human answer = gold label (upper bound)" until Seckin answers. The bar of section 5 is unchanged and is read on the section 5 measures.

## Addendum A2 (2 December 2026 12:10 +0300, D-1150): step 1 also read as (d)+LoRA

Written before the 13:21 read time and before any step 1 reply was opened (no step 1 reply, interim score or
B1 answer of these 47 tables exists in the lead's hands; the B1 run below has not been launched). Sections 1 to
9 and addendum A1 are unchanged: the pre-registered read (L) against (a), plain Shimmer the headline of that
table, stays exactly as written and is reported as recorded, labelled "plain Shimmer+LoRA".

Why: D-1150 makes the quote-checked system (arm (d) of NEWPOOLS, quote gate and fallback) Shimmer from now on,
and the adapter goes into it. Step 1 is therefore ALSO read as (d)+LoRA.

- (d), exactly as newpools_read.py's quote arm defines it: `benchmark/baselines/newpools_read.py quote read`
  calls quote_read.main unchanged (newpools_read.py:80 imports it, :58 pins quote_read.py to SHA-256
  dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc, commit 864a63ed; its `_add_quote`,
  newpools_read.py:190, only re-clusters rows). The rule is `build_quote_arm`, benchmark/baselines/quote_read.py:233
  to 277 of those committed bytes: s unreadable gives b (ABSTAIN when b is unreadable too); s and b readable and
  different keeps s only when a finding of the item's rule passes the quote gate (`finding_passes`,
  quote_read.py:120; per item `quote_gate`, :214, and `quote_gate_detail`, :187), else b; otherwise s. The
  document text of the gate is each item's staged context file `workload/context/<document id>.md`.
- (d)+LoRA = the step 1 Shimmer+LoRA runs (arm (L), commit 3f9b5c67, external/s05/ADAPTER_LORA_20261201/shimmer_adapter_step1)
  composed by that rule with one B1 run on the same 47 tables (218 statements).
- Comparator: (d) without the adapter on the same 218 statements = the plain Shimmer runs already recorded
  (arm (a), e9cccd28, shimmer_b3_g0 to g3, section 4) composed by the same rule with the SAME B1 run. The B1
  answers are identical in both lines; only s differs.
- The B1 run: commit e9cccd287d64a628b7b1bc546bc901fdcb00941c (the plain Shimmer commit NEWPOOLS' B1 ran with),
  the same pin and install lock as section 4, `--arms B1` only, the bare model with no adapter, staged in
  external/s05/ADAPTER_B1_20261202/staged (the 47 workloads and keyless b1/items.json copied from
  shimmer_staged_v2, b1/replay_prompts.json built as NEW_SEMTAB_BIG/build.py b1_replay_prompts builds them:
  doc_judge.build --b1 under benchmark/baselines/doc_judge_prompt_j1.json, D-1111, form b1, groups judge_direct
  and judge_reason, one prompt an item in each; no label read), staged_digests.json SHA-256
  4cc52615f9596cc53586c1dbc4ac64f9d55879cd118ec80a7f02c4354a3a0d56, passes file passes_b1.json byte-equal to
  NEW_SEMTAB_BIG's (SHA-256 3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f). Start file
  docs/loop/private/role_starts/start_adapter_b1.cmd. B1's label per item is read as the NEWPOOLS np_sem reading
  of 2 December reads it (fallback_read over beta_read.py, b1_floor_v2, D-1145).
- Composing script: none is pinned now. It will be a script in tools/adapter_lora that applies `build_quote_arm`
  (imported, not copied) to score_dev judged rows and writes headline_rows-form files for paired_dev.py; it is
  committed with fixture checks before any B1 reply of this slice is read, and is marked "script committed after
  the plain read, before any B1 reply of the slice was read" if it lands after 13:21.
- Bar: the outcome words of section 5, applied to (d)+LoRA minus (d) in place of (L) minus (a), on the 218
  headline statements, accuracy and two-class macro-F1 at full coverage, paired_dev.py's article clusters
  (field `unit` of eval.jsonl), seed 20261202, 10000 draws. Outcome word 1 counts (L)'s items as section 5 does
  and, for (d)+LoRA, also states the B1 items that did not end exit 0. The kept and taken counts (rule 2 applied,
  kept Shimmer, took B1, rule 1 replacements, by relation) are printed beside every (d) figure.
- Rules 20 and 21 as addendum A1: every figure is written whatever a gate says, with the gate line beside it;
  rule 21's budgeted figures from budgeted_score.py beside both (d) lines and B1.
- Naming: "(d) = Shimmer (quote-checked), composed after the two arms ran" and "(d)+LoRA"; B1 is shown beside
  them. Plain Shimmer stays the headline of the section 5 table; in the A2 table (d) is the headline and (d)+LoRA
  the named second system (rule 11).
- Composing script (2 December 2026, after D-1159's B1 run returned; script committed after the plain read, before
  any B1 reply of the slice was read): tools/adapter_lora/a2_compose.py SHA-256
  7399697e606ea9533b8cfb3cbce9270c73e8cb24446a55e4cd88220a9b68aab2 with fixture checks a2_compose_checks.py SHA-256
  050f295ec1e3b29822942b6a82b2825db10298c5dac771314453f9cbe97eaad7 (62 checks PASS; quote gate, context comparison
  and pass precheck each neutralised fail and restored pass), in the commit that adds this line. It imports
  quote_read.build_quote_arm and quote_gate_detail (dab9b6f4) and b1_floor_v2.b1_arm_v2 (f705d7af) unchanged; s is
  each arm's score_dev judged rows (headline_rows.py --score-out), b is B1 read two-class as np_sem reads it, with
  development keys written from eval.jsonl as b3_read.py writes them; it writes headline_rows.py --replies files for
  (d) or (d)+LoRA and for B1, scored by headline_rows.py and paired_dev.py unchanged.

## Addendum A3 (2 December 2026, before AL1's read at 16:25:04; D-1172 dated re-attempt; plan750_r2 item 6)

Written by a lead helper before AL1's read time and before any AL1 reply, interim score or hand-back was opened.
The lead opens no AL1 hand-back (REQ-AL1-SCORE-20261202 or any other AL1 result file) until this addendum and
docs/loop/stages/RL_ADAPTER_READ_PREREG_20261202.md are both committed. Sections 1 to 9 and addenda A1 and A2 are
unchanged and keep their own reads. A3 is a PILOT: it decides nothing about the beta and is never a held-out claim.

### A3.1 What is read

The (L) arm alone (Shimmer's pipeline part B3 with the SFT adapter of section 1) on AL1's micro tables, composed by
the (d) rule with AL1's own B1 run, against AL1's QS-before and B1 rows. No new plain-Shimmer or B1 run.

- Code: 4be5167cedb835ca96066416b325dd649e0718d6 on branch adapter/identity-fix (also on backup-private), parent
  3f9b5c67068d1767510899b05cf072f0d6777719 (the (L) commit of section 4, adapter switch on). Diff 3f9b5c67..4be5167c
  is 3 files: scripts/agent_wrapper.py, scripts/reply_records.py, tools/adapter_identity_checks.py (the identity fix:
  a call on an adapter-wrapped model writes adapter_identity, with engine, adapter folder and file hashes, on its reply
  record). Both ids checked with `git rev-parse` on 2 Dec. config/adapter_lora.json at 4be5167c names the SFT adapter
  (adapter_sft, 1abb661c... and adabe213..., as section 1).
- Same pin, install lock and decoding as section 4 and AL1 (pin_bcv_e9cccd28.json 56eedc87..., install.lock
  2e585327...). Staged set: AL1's, unchanged (<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/AL1_STAGED/al1_staged_r2,
  staged_digests.json ead4362d..., AL1 prereg section 3); no new staging, no answer key in it.

### A3.2 Tables: one sealed nested order, two sizes (written before any AL1 figure exists)

- Script: tools/adapter_lora/a3_select.py SHA-256 9ee65fac35455e537faa1a3569c991d16055e2e79fe3a5fad1271d8addfea953,
  fixture checks tools/adapter_lora/a3_select_checks.py SHA-256
  53f09ed5f137612947a3eaa40bafd213e3043753115f53bccbb1eaf06ccb819e (5 of 5 PASS: nesting, determinism, label guard,
  pin guard, comparator guard), committed with this addendum. It reads AL1_SET_R2.json (SHA-256
  587f5ba4addd6c63a921df73326de289a98458791f67dc94c8eadfaccbc9b63b, refused on any other bytes), only its "tables"
  list and items' article, item_id, source and table keys; an item with any other key is refused. It has no label
  access: the set holds no label and no key, reply or score file is an input.
- The rule, exactly: (1) the micro articles are the articles of every item whose source is micro_3 or micro_4; (2)
  sorted as text, then `random.Random(20261202).shuffle`; this is the sealed order, whole articles; (3) inside an
  article its tables in table number order, each with its AL1 bundle id al1_NNN (its 1-based position in the set's
  tables list, AL1's staging order); (4) base = the longest prefix of whole articles in that order with at most 6
  tables; larger = all 12 micro tables; rl3 = the longest prefix with at most 3 tables (used only by the RL read under
  give-way step 5). Each size is a prefix of the next: the base is the first part of the larger set.
- Run on 2 Dec (`order`, output external/s05/ADAPTER_A3_20261202/A3_ORDER.json SHA-256
  42c50f7817e11a2059069ebdfcbe031469c46490a03ebf3b415b02322ae53a62; the folder is gitignored, the file is pinned here):

| Position | Article | Source | Tables (bundles) | Statements | Cumulative tables / statements |
|---|---|---|---|---|---|
| 1 | 20930 | micro_4 | 20930:t0, t1 (al1_046, al1_047) | 6 | 2 / 6 |
| 2 | 20768 | micro_4 | 20768:t0, t1, t2 (al1_031, al1_032, al1_033) | 13 | 5 / 19 |
| 3 | 20628 | micro_4 | 20628:t0 (al1_008) | 4 | 6 / 23 |
| 4 | 20746 | micro_3 | 20746:t0, t1, t2 (al1_024, al1_025, al1_026) | 16 | 9 / 39 |
| 5 | 20885 | micro_4 | 20885:t0 (al1_040) | 2 | 10 / 41 |
| 6 | 20681 | micro_3 | 20681:t0, t1 (al1_019, al1_020) | 13 | 12 / 54 |

- Base: positions 1 to 3, 6 tables, 23 statements, 3 articles: al1_046,al1_047,al1_031,al1_032,al1_033,al1_008.
  Larger: all 6 articles, 12 tables, 54 statements: base plus al1_024,al1_025,al1_026,al1_040,al1_019,al1_020.
- Size chosen once, at launch, by the money rule alone (plan750_r2 section 4 rules (a), (b) and (c) and the give-way
  order, step 3 "the larger sizes of items 5 to 9"): the larger size if those rules admit its cap at the launch
  reading, else the base. Chosen before any figure exists, written in DECISIONS with the guard reading before the
  launch, never changed after. Statement class counts per size are not computed here (that needs labels); role B
  reports them beside the figures.

### A3.3 Line 54 changes for this addendum only

Section 3 line 54 says the NEWPOOLS sets "are read sets with their own one-look rules and are not used here". micro_3
and micro_4 are NEWPOOLS sets. For A3 only, that line changes: the micro tables are used, after their one look in AL1.
For every other read of this pre-registration line 54 stands unchanged.

- Training data: none of the 6 micro articles is in sft.jsonl, grpo.jsonl or eval.jsonl, by the `unit` field and by
  the builder item id (SHA-256 of "adapter-lora-20261201|article:tK:statement", first 12 characters) of all 54 statements,
  checked 2 Dec on data_v2 (sft c17480fc..., grpo 47a7c33c..., eval ad3113cb...) and data_v1 (sft b7188ffa..., grpo
  7ffa03e5..., eval ef4afba1...): 0 hits in each; AL1's draw recorded the same (micro_dropped_sft 0,
  micro_dropped_eval 0, micro_in_grpo 0). The builder removed every NEWPOOLS article (contamination.json eeb8737b...).
- They are not unseen: AL1 read them once (its three run arms and its scoring at 16:25:04). Their figures in AL1 are
  known to the lead after the read; the selection above is fixed before.

### A3.4 Label on every figure (verbatim)

"pilot; items read once in AL1 at 16:25; adapter trained on grpo, these tables are micro_3/micro_4"

(The label is kept verbatim as ordered. For accuracy beside it: the SFT adapter's own training rows are sft.jsonl;
grpo.jsonl is the pool section 3 line 48 treats as trained on; the micro tables are in neither, A3.3.)

The selection line of AL1 also stands beside every composed figure: "the quote-checked system was selected on these
test sets (D-1150); this round's items are new to it". Factors (FACTORS-A): (L) runs in a later session on other
machines, mode `component`, commit 4be5167c; AL1's B3-before ran in mode `system` at e9cccd28. These differences are
inside every A3 difference and are named beside it.

### A3.5 Comparator rows: AL1's read-time line only (rule 13)

- QS-before, B3-before and B1 are AL1's rows as written at AL1's read time (16:25:04) by role B's REQ-AL1-SCORE-20261202:
  its READS before file, its unfinished list and its ROWS_AL1.jsonl, each named by SHA-256 (TO_FILL from role B's
  hand-back, digests only, filled after this commit). Any AL1 row that arrived after AL1's read time (rule 13's own
  later line) is excluded from A3: an item unfinished at AL1's read stays F in B1, B3-before and QS-before here too.
- The (L) capture composes (L)'s B3 rows with AL1's B1 run folders exactly as role B held them at AL1's read (the
  same copy, by folder digest: TO_FILL from role B). a3_select.py `filter --al1-rows ROWS_AL1.jsonl` refuses (exit 2)
  if any kept B1, B3_before or QS_before row differs from AL1's read-time row.

### A3.6 Scoring path (role B, by script, after A3's read time)

Pinned, unchanged:

| File | SHA-256 | Commit |
|---|---|---|
| benchmark/baselines/al1_rows.py | b94e0a8e89de0787316e2a81c8294e0af3a97d2c2d369c9dd5cebce868a505d8 | 7812f06e4f0eac62431182f7ae0928bed13f38f4 |
| benchmark/baselines/al1_paired.py | d951d475e30f8c5c70518be8560bca40a41fcae2accd73c0fbb48b909d172e77 | 4de26f65b659d2689202878e2381c4f4749d28c7 |
| benchmark/baselines/budgeted_score.py | a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34 | as AL1 section 5 |
| benchmark/baselines/system_read.py (the one composition path, through al1_rows.py capture) | 942eb41cce25c5548e888e6c6a58e3fb0e417df564a87b0c3357a6566bf67cdd | 7812f06e |
| tools/adapter_lora/a3_select.py | 9ee65fac35455e537faa1a3569c991d16055e2e79fe3a5fad1271d8addfea953 | this commit |

Key source: AL1's, as REQ-AL1-SCORE-20261202 uses it on role B's side (AL1 items are not in eval.jsonl; their gold is
the SEM-TAB manual-train XML pool, folder digest 329409974a7d5058280ac986b8b0a94a1ac9d81458c5ea4b11b78a876ac3bb08,
read by system_read.py as AL1 reads it). The lead never opens it. Key file digest as role B used it: TO_FILL (role B).

Steps:
1. `al1_rows.py capture --score-wt WT --side after --reads-out READS_L.jsonl -- read --plan PLAN_L.json --k 1 --out
   REPORT_L.json`, WT the reader worktree at 7812f06e, PLAN_L.json naming (L)'s run folders as the B3 part and AL1's
   B1 run folders (A3.5) as the B1 part (plan file written by role B in the form of AL1's after-side plan: TO_FILL).
2. `al1_rows.py rows --items AL1_SET_R2.json --reads-before AL1's READS before file --reads-after READS_L.jsonl
   --unfinished UNFINISHED_A3.json --out ROWS_A3_ALL.jsonl`. UNFINISHED_A3.json = AL1's unfinished entries for B1 and
   B3_before, plus every (L) item with no result at A3's read time under B3_after. Items outside the chosen size have
   no (L) row and fall out at step 3.
3. `a3_select.py filter --order A3_ORDER.json --size base|larger --rows ROWS_A3_ALL.jsonl --al1-rows ROWS_AL1.jsonl
   --out ROWS_A3.jsonl` (the size chosen at launch).
4. `al1_paired.py --rows ROWS_A3.jsonl --out PAIRED_A3.json` (per-arm figures through budgeted_score.py; pairs with
   article clusters, 10000 draws, seed 20261202, as AL1 section 5).

Naming in every table: arm B3_after = "B3 with the SFT adapter, (L)"; QS_after = "(d)+LoRA"; QS_before = "(d), AL1
read-time row"; B1 = "B1, AL1 read-time row". Headline: (d)+LoRA minus (d), BA at the 5 percent budget. Beside it
with intervals, no outcome word: BA at 0 and 10 percent, strict accuracy, (L) minus B3-before; and (d)+LoRA minus B1
with the no-harm words. al1_paired.py's own printed words are AL1's and are not used for A3; the words below are.
Rules 20 and 21: every figure is written whatever a gate says, the gate line beside it; rule 21's per-arm figures
(N, C, W, A, F, BA at 0, 5, 10, coverage, selective accuracy, escalation rate, strict accuracy, effective
reliability, F rate) for every arm, with AL1's "A from the reader reason abstain" count and the share taken from B1.

### A3.7 Smallest visible difference (AL1 section 5's method)

Same assumptions as AL1's power section (8 percent of statements change between the two composed arms, design effect
1.3, t quantiles on articles minus 1 degrees of freedom): SE = sqrt(0.08 / n) x sqrt(1.3).

| Size | Statements n | Articles | SE | 95 percent half-width | Smallest difference shown with 80 percent power |
|---|---|---|---|---|---|
| base | 23 | 3 | 0.0672 | 4.303 x SE = 0.289 | (4.303 + 1.061) x SE = 0.361, about 36 points |
| larger | 54 | 6 | 0.0439 | 2.571 x SE = 0.113 | (2.571 + 0.920) x SE = 0.153, about 15 points |

(plan750_r2's "about 20" and "13 to 15" points used normal quantiles; the t form above is AL1's method and is wider.)
With 3 articles the paired cluster bootstrap has at most 10 distinct resamples, with 6 at most 462: the intervals are
coarse and are said so beside the figures. Nothing short of a gross difference can show at either size.

### A3.8 Outcome words, fixed now (pilot words; none can move the adapter into the beta)

1. Gate line, beside the figures, never in place of them (rule 20): "run not valid" when fewer than all chosen tables of
   (L) end exit 0 with integrity passed, or any local_auditor reply record of (L) lacks adapter_identity or carries a
   folder or file hash other than adapter_sft, 1abb661c... and adabe213... (field check only, no reply text; checking
   script TO_FILL, role B, counts only).
2. "Loads and runs inside quote-checked Shimmer; no difference shown at pilot size": the gate is not written and the
   interval of the headline holds 0.
3. "Pilot: lower on these tables": hi below 0. Goes to the adapter's issue as a lesson; it closes nothing by itself.
4. "Pilot: higher on these tables, not a claim": lo above 0. It opens nothing by itself; entry still needs section 5
   outcome 4's path (a held-out read under its own pre-registration).
- No-harm words for (d)+LoRA minus B1, as AL1: "no harm shown" when lo is above minus 0.03, "harm not ruled out"
  otherwise (at these sizes the second is expected).
- No result is called passed, met or beaten.

### A3.9 Machine A, run lines and money (plan750_r2 items 6 and 7, step L1)

Machine A is shared with the RL read (RL_ADAPTER_READ_PREREG_20261202.md) by `--reuse`; it is launched only when both
jobs are staged, pre-registered and ready (never waits warm for a dependency), at step L1: attempt 4 closed, this
addendum and the RL prereg committed, the identity fix in the run commit (4be5167c), and the launch rules (a), (b) and
(c) of plan750_r2 section 4 passed at the guard's reading. The first launch's `--hold-minutes` covers both jobs.

Base size (from plan750_r2 item 6):

    py -3.12 -X utf8 tools/loop/light_run.py run --commit 4be5167cedb835ca96066416b325dd649e0718d6 --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json --install-lock external/s05/LIGHT_RUN/install.lock --staged <USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/AL1_STAGED/al1_staged_r2 --items al1_046,al1_047,al1_031,al1_032,al1_033,al1_008 --arms B3 --component B3-with-SFT-adapter-4be5167c-on-AL1-micro-tables-its-B1-part-is-the-AL1-B1-run --types gpu_1x_a10 --purpose adapter-a3-L --hold-minutes 60 --run-minutes 35 --item-minutes 15 --keep-warm --out external/s05/ADAPTER_A3_20261202/runs/L

Larger size: the same line with `--items al1_046,al1_047,al1_031,al1_032,al1_033,al1_008,al1_024,al1_025,al1_026,al1_040,al1_019,al1_020
--hold-minutes 110 --run-minutes 60`. Then the RL job by `--reuse` (its prereg), its last call without `--keep-warm`,
then `light_run.py terminate --name <machine>` if the machine is still up.

| Size | Hold | Cap (0.0419 a hold minute) | Worst, controller bound (cap - 0.22, kept warm) | Expected | Source |
|---|---|---|---|---|---|
| base (items 6 and 7 on A) | 60 | 2.52 | 2.30 | 1.25 | plan750_r2 item 6 |
| larger (both jobs, 12 tables each) | 110 | 4.61 | 4.39 | about 2.15 ((990 + 24 x 208) s / 3600 x 1.29) | computed here by plan750_r2 section 1's formula, not in plan750_r2: TO_CHECK by the lead before launch |

Per-table time 208 s from the adapter smoke (section 6), 3.5 minutes in plan750_r2 (its section 7: not verified at
this size). A dry plan of the line above (light_run's own system_decision, decoding check against the pin, item_list
for the staged AL1 items) passes on the laptop before launch: TO_FILL (result line).

Read times (rule 13), written in DECISIONS before the launch with T0 = machine A's first launch time and never moved:
base, (L) read at T0 + 50 minutes; larger, T0 + 80 minutes. An (L) table unfinished then counts F in B3_after and
QS_after (al1_rows.py) and is read later on its own line, never replacing the read-time figure. No retry of any table
before the read time; a machine fault before any model call is rerun once under rule 13 and read on its own line.

### A3.10 TO_FILL left at commit (each filled by digest or result line, never after reading an A3 figure)

1. AL1 READS before, unfinished list and ROWS_AL1.jsonl SHA-256 (A3.5), from role B's AL1 hand-back.
2. AL1 B1 run folders' digest as role B held them at AL1's read (A3.5).
3. Key file digest as role B used it (A3.6).
4. PLAN_L.json form and digest (A3.6 step 1).
5. Identity-field checking script (A3.8 word 1).
6. Dry plan result of the run line (A3.9); larger-size hold and money TO_CHECK (A3.9).
7. Size chosen and guard reading, DECISIONS line before launch (A3.2); T0 and read time (A3.9).
