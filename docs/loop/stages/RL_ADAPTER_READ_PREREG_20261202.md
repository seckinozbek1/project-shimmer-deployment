# RL (GRPO) adapter read inside Shimmer: pre-registration (PILOT, 2 December 2026)

Status: committed before AL1's read at 16:25:04 (plan750_r2 item 7, section 6 line 2). Written by a lead helper
before any AL1 reply, interim score or hand-back was opened. The lead opens no AL1 hand-back until this file and
addendum A3 of docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md are both committed. Development material
only; a PILOT: it decides nothing about the beta and is never a held-out claim. TO_FILL slots are listed in section 10
and are filled by digest or result line only, never after an RL figure is read.

## 1. The question

Does the RL adapter (GRPO, a2-20261201/adapter_grpo), loaded inside quote-checked Shimmer in place of the SFT adapter,
load, record its identity on every reply record, and stay not grossly worse than quote-checked Shimmer without an
adapter, on the same AL1 micro tables as addendum A3? Known before (development slice, outside Shimmer, FOR_SECKIN
1 Dec 22:09, results/a2-20261201/DEV_TABLE.json): SEM-TAB 247 statements, RL 0.765 [0.717, 0.810] against plain
Shimmer 0.790 and SFT 0.858; RL minus SFT minus 0.093; on ContraDoc the RL adapter called 10 of 12 documents
contradictory (0.833 mostly from that tendency, not judged a reliable gain).

## 2. The adapter, by its files

From external/s05/ADAPTER_LORA_20261201/results/a2-20261201/ADAPTER_MANIFEST.json (SHA-256
59b940eded6aad09ac314c5e39377032aae8f96ad13b38c9535feaa830bdcb73, written on the persistent file system at training end
by tools/adapter_lora/setup_remote.sh):

| File | SHA-256 |
|---|---|
| adapter_grpo/adapter_model.safetensors | a2352eef46857782fd72f8ad936f794e4c957e61a6d12941a718541e45a95c49 |
| adapter_grpo/adapter_config.json | 0ad955fbb3d36388eb08f476ce5882c3105a636efbd66954e8a8eb6a4d23314a |

- Folder on the persistent Lambda file system: /home/ubuntu/shimmer-filesystem/work/adapter_lora_20261201/a2-20261201/adapter_grpo
  (inferred from the manifest's relative name beside adapter_sft, whose folder section 4 of the adapter prereg names;
  the file system itself was not listed, no machine). The loader (scripts/adapter_lora.py) refuses any other bytes and
  any base other than unsloth/phi-4-bnb-4bit; a refusal is outcome word 1.
- Training record (results/a2-20261201/progress.jsonl, ids and counts only): "sft saved" (1000 rows); GRPO "grpo
  prompts" twice with init grpo_ckpt/checkpoint-25 (318 kept, then 212 kept, generations 4, temperature 1.1); "grpo
  saved" at 52 steps; ALL_DONE. The GRPO phase starts from adapter_sft by default (tools/adapter_lora/adapter_train.py
  line 297, `--grpo-init` default adapter_sft; file SHA-256 5b6e9686cf4946444356026952a79a9f239ff5b9498abbad48bc5926581a6043,
  untracked in git); the record of the first GRPO start before checkpoint-25 (the run cut by D-1129 at step 31) is not
  in progress.jsonl: TO_CHECK, not needed for section 4.

## 3. The run commit

- RL commit: TO_FILL. It is 4be5167cedb835ca96066416b325dd649e0718d6 (branch adapter/identity-fix, the identity fix on
  top of 3f9b5c67068d1767510899b05cf072f0d6777719) plus one changed file, config/adapter_lora.json: adapter_dir the
  adapter_grpo folder of section 2, files adapter_model.safetensors a2352eef... and adapter_config.json 0ad955fb...,
  base_model unsloth/phi-4-bnb-4bit, enabled true. Nothing else differs; the diff against 4be5167c is checked to be that
  one file before launch. Its full id is written here and in DECISIONS before the launch.
- Same pin, install lock and decoding as addendum A3 (pin_bcv_e9cccd28.json 56eedc87..., install.lock 2e585327...);
  staged set AL1's (al1_staged_r2, staged_digests.json ead4362d...), unchanged.

## 4. Were the micro tables in its training or development data

No, by ids and digests (checked 2 Dec, no text and no label read). The RL adapter was trained on sft.jsonl rows (through
its SFT start) and grpo.jsonl rows and developed (chosen against) on eval.jsonl, of data_v2 (the run's development
phases generated "of 266", eval.jsonl data_v2's row count; data_v1's is 259). For the 6 micro articles (20628, 20681,
20746, 20768, 20885, 20930) and all 54 micro statements: 0 hits by the `unit` field and 0 hits by the builder item id
(SHA-256 of "adapter-lora-20261201|article:tK:statement", first 12 characters) in each of data_v2 sft.jsonl (c17480fc...),
grpo.jsonl (47a7c33c...), eval.jsonl (ad3113cb...) and data_v1 sft.jsonl (b7188ffa...), grpo.jsonl (7ffa03e5...),
eval.jsonl (ef4afba1...). AL1's draw recorded the same (micro_dropped_sft 0, micro_dropped_eval 0, micro_in_grpo 0),
and the builder excluded every NEWPOOLS article (contamination.json eeb8737b...). Unknown: the base model's own
pretraining data. Label consequence: the micro tables are not trained-on or development items for this adapter; they
are read once in AL1, so never unseen.

## 5. Tables: the same sealed nested order as addendum A3

tools/adapter_lora/a3_select.py (SHA-256 9ee65fac35455e537faa1a3569c991d16055e2e79fe3a5fad1271d8addfea953; checks
a3_select_checks.py 53f09ed5..., 5 of 5 PASS), its rule as addendum A3.2: micro_3 and micro_4 articles sorted as text,
`random.Random(20261202).shuffle`, whole articles; output A3_ORDER.json SHA-256
42c50f7817e11a2059069ebdfcbe031469c46490a03ebf3b415b02322ae53a62. The order: 20930 (al1_046, al1_047), 20768
(al1_031, al1_032, al1_033), 20628 (al1_008), 20746 (al1_024, al1_025, al1_026), 20885 (al1_040), 20681 (al1_019,
al1_020).

- Base: the first 6 tables (3 articles, 23 statements). Larger: all 12 (54 statements). Give-way step 5 of plan750_r2:
  rl3, the longest prefix with at most 3 tables = 20930 alone (al1_046, al1_047; 6 statements).
- The RL read takes the same size as the (L) read on machine A, chosen once at launch by the money rule alone
  (plan750_r2 section 4 rules (a), (b), (c) and the give-way order); rl3 only if give-way step 5 is reached. Written
  in DECISIONS before the launch, never changed after.
- Line 54 of the adapter prereg (NEWPOOLS sets not used) is set aside for this read as for A3 only.

## 6. Label on every figure (verbatim)

"pilot; items read once in AL1 at 16:25; adapter trained on grpo, these tables are micro_3/micro_4"

Beside it: AL1's selection line ("the quote-checked system was selected on these test sets (D-1150); this round's
items are new to it"), and the factors: later session, other machine, mode `component`, RL commit, against AL1's
B3-before in mode `system` at e9cccd28.

## 7. Comparator rows, scorers and key (as addendum A3.5 and A3.6)

- QS-before, B3-before and B1 are AL1's read-time rows only (rule 13: rows arriving after 16:25:04 excluded; an item
  unfinished at AL1's read stays F). a3_select.py `filter --al1-rows ROWS_AL1.jsonl` refuses any differing comparator
  row. The RL capture composes RL's B3 rows with AL1's B1 run folders as role B held them at AL1's read.
- Scorers, pinned, unchanged: benchmark/baselines/al1_rows.py b94e0a8e89de0787316e2a81c8294e0af3a97d2c2d369c9dd5cebce868a505d8
  (7812f06e), benchmark/baselines/al1_paired.py d951d475e30f8c5c70518be8560bca40a41fcae2accd73c0fbb48b909d172e77
  (4de26f65), benchmark/baselines/budgeted_score.py a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34,
  benchmark/baselines/system_read.py 942eb41cce25c5548e888e6c6a58e3fb0e417df564a87b0c3357a6566bf67cdd (7812f06e),
  tools/adapter_lora/a3_select.py 9ee65fac... .
- Key source: AL1's, on role B's side (AL1 items are not in eval.jsonl; gold from the SEM-TAB manual-train XML pool,
  folder digest 329409974a7d5058280ac986b8b0a94a1ac9d81458c5ea4b11b78a876ac3bb08); the lead never opens it.
- Steps: A3.6 steps 1 to 4 with READS_RL.jsonl, PLAN_RL.json, UNFINISHED_RL.json, ROWS_RL_ALL.jsonl, ROWS_RL.jsonl and
  PAIRED_RL.json in place of the (L) names. Naming: B3_after = "B3 with the RL adapter"; QS_after = "(d)+RL"; QS_before
  = "(d), AL1 read-time row"; B1 = "B1, AL1 read-time row". Headline: (d)+RL minus (d), BA at the 5 percent budget.
  Beside, with intervals and no outcome word: BA at 0 and 10 percent, strict accuracy, RL B3 minus B3-before; (d)+RL
  minus B1 with the no-harm words. Also beside, no interval: the A3 (L) per-arm figures on the same tables (same rows
  for the comparator, so the two adapters can be read side by side; no paired RL-minus-SFT interval is computed).
- Rules 20 and 21: every figure written whatever a gate says, gate line beside; the full rule 21 per-arm figures.

## 8. Smallest visible difference and outcome words

Same method and figures as addendum A3.7 (AL1 section 5's, t on articles minus 1): base, 23 statements in 3 articles,
smallest difference shown with 80 percent power about 36 points (half-width 0.289); larger, 54 in 6, about 15 points
(half-width 0.113); rl3, 6 statements in 1 article: no interval is possible (one cluster), figures are descriptive only.

Outcome words, fixed now:

1. Gate line beside the figures (rule 20): "run not valid" when fewer than all chosen tables end exit 0 with integrity
   passed, or the loader refused, or any local_auditor reply record lacks adapter_identity or carries a folder or
   file hash other than adapter_grpo, a2352eef... and 0ad955fb... (field check only, no reply text; script TO_FILL).
2. "Loads, records its identity, no gross difference shown": gate not written, headline interval holds 0.
3. "Pilot: grossly worse on these tables": hi below 0 and the point difference at or below minus the smallest visible
   difference of its size. Lesson to the adapter's issue; the RL adapter is not carried further on tables.
4. "Pilot: lower on these tables": hi below 0 otherwise. "Pilot: higher on these tables, not a claim": lo above 0.
- No-harm words for (d)+RL minus B1 as AL1: "no harm shown" when lo is above minus 0.03, else "harm not ruled out".
- Nothing here can move the RL adapter into the beta; no result is called passed, met or beaten.

## 9. Machine, run line, money and read time

On machine A by `--reuse` after the (L) job of addendum A3 has ended (plan750_r2 item 7, inside A's hold; no own cap,
no own guard pass: the first launch's `--hold-minutes` covers it; `reuse_refusal` checks only the time left):

    py -3.12 -X utf8 tools/loop/light_run.py run --reuse <machine A name> --commit <RL commit, section 3> --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json --install-lock external/s05/LIGHT_RUN/install.lock --staged <USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/AL1_STAGED/al1_staged_r2 --items al1_046,al1_047,al1_031,al1_032,al1_033,al1_008 --arms B3 --component B3-with-RL-GRPO-adapter-on-AL1-micro-tables-its-B1-part-is-the-AL1-B1-run --types gpu_1x_a10 --purpose adapter-rl-read --run-minutes 30 --item-minutes 15 --out external/s05/ADAPTER_A3_20261202/runs/RL

Larger size: `--items` all 12 bundles in the section 5 order and `--run-minutes 55`; rl3: `--items al1_046,al1_047
--run-minutes 15`. No `--keep-warm` on this last job; then `light_run.py terminate --name <machine A name>` if the
machine is still up. Money: inside machine A (addendum A3.9: base cap 2.52, controller bound 2.30, expected 1.25 for
both jobs, plan750_r2 item 6; larger hold 110, cap 4.61, TO_CHECK). Dry plan of this line passes before machine A
launches: TO_FILL.

Read time (rule 13), written in DECISIONS before machine A's launch, with T0 = machine A's first launch time, never
moved: base T0 + 85 minutes; larger T0 + 140 minutes; rl3 T0 + 70 minutes. An RL table unfinished then counts F and
is read later on its own line. No retry before the read time; a machine fault before any model call is rerun once
under rule 13 on its own line.

## 10. TO_FILL and TO_CHECK left at commit

1. RL commit full id and its one-file diff check (section 3).
2. AL1 READS before, unfinished list, ROWS_AL1.jsonl and B1 run folder digests; key file digest (section 7, from role
   B's AL1 hand-back, digests only).
3. PLAN_RL.json form and digest (section 7).
4. Identity-field checking script (section 8 word 1).
5. Dry plan result of the run line; larger-size money TO_CHECK (section 9).
6. Size chosen, guard reading, T0 and read time, DECISIONS lines before launch (sections 5 and 9).
7. TO_CHECK, not blocking: the first GRPO start's record before checkpoint-25 (section 2); the adapter_grpo folder
   path on the file system (section 2), proven by the loader at run time.
