# REQUEST_ROLE_S_GENLABEL2_V2VAL1_B1_SELECT (DRAFT, lead helper, 30 Nov 2026; not sent, nothing run)

Marks: TO_FILL is a value the lead fills before sending (see GEN_LABEL2_V2VAL1_NOTES_DRAFT.md). The lead changes nothing else.

You are role S. Step GENLABEL2_V2VAL1_B1_SELECT, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief, build, sheet, label or reply text, and do not print an item id: your answers hold counts, digests, USD figures and fixed names only (D-1108: the lead reads no v2val_1 key, label or figure before the development bar is written).

GEN_LABEL2 labels the 40 kept items of v2val_1 (generation finished; pre-registration draft docs/loop/stages/drafts/GEN_API_V2_LABEL_PREREG_V2VAL1_DRAFT_20261130.md) in batches, each under its own step cap of 4.99 USD. This session (1) writes the ordered list of the 40 kept ids into a counting launch folder, (2) selects and counts all 40 (no paid step runs from the counting folder), (3) plans every batch by the batch rule, and (4) selects batch 1. It uses the working copy `<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt` (at 2a23674dce440d46070866756600db45915a0005 unless the lead names another commit here: TO_FILL_COMMIT; do not touch it).

The lead put two launch folders there, each with launch.py, api_sender.py, lead_steps.py, test_launch.py and run_values.json (set v2val_1, the six sources gen_api11_val_a1, b1, a2, b2, a3, b3, prereg_rel, commit, work_dir, launch_dir, to_lead_dir filled; the item_ids key is left out on purpose, and dev_items, batch_size, the caps, the deadlines and dev_sheets_sha256 are TO_FILL):
- counting folder `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT`;
- batch 1 folder `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_B1`.
The lead also put the helper `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py` (SHA-256 TO_FILL_TOOL_SHA256) and the counting script `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py` (SHA-256 c0917e53879511667b62320b1da182c75642bcd635dd72748acffa8cdb6f79f7, or the lead's v2val_1 form: TO_FILL_COUNT_SHA256). This request lets batch_plan.py write exactly these keys of a launch folder's run_values.json and nothing else: `item_ids`, `dev_items`, `batch_size`, `step_cap_usd`, `cap_round1_usd`, `cap_round2_usd`, `cap_settle_usd`, `refusal_stop`, `deadline_seconds`, `settle_deadline_seconds`. Do not edit any file by hand. The pilot folders and every other launch folder stay as they are.

1. Check the two helper files. Each SHA-256 must equal the value named above, keeping the double quotes. A different value or a missing file: STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py" SHA256
```

2. Make the folders (each must not exist yet; if a command says it exists, STOP; if a parent is missing, make it with its parent):

```
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_COUNT\work
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_B1\work
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN
mkdir <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\COUNT
mkdir <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\B1
```

3. Check the working copy. The first must print exactly 2a23674dce440d46070866756600db45915a0005 (or the commit the lead named above); the second nothing at all. Any other result: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt status --porcelain --untracked-files=all
```

4. The ordered list of the 40 kept ids. batch_plan.py ids reads your six sealed files KEPT_IDS_A1.json, KEPT_IDS_B1.json, KEPT_IDS_A2.json, KEPT_IDS_B2.json, KEPT_IDS_A3.json, KEPT_IDS_B3.json (in that order, each {"step", "kept_ids"}, ids kept in the order the file holds them, which is recorded seed order), checks each file's id-list digest (the ids one per line, each line ended by LF, UTF-8) against the value given, refuses an id twice, and writes `item_ids` (40), `dev_items` 40 and `batch_size` 40 into the COUNTING folder's run_values.json only. It prints, per file, the step, the count and the digest, then the total and the digest of the 40. Expected: A1 16 2724f229ff6e43ed8010897ba89cdcf4fc952dff41214c8b74fafc910716b688, B1 15 10d92e21012b99d7a446a15ffa303ab014873eec91e78f73d95f590ab6fc395f, A2 3 40e2c7a72ccca1789e1cb1d663f39ba34506afe837b2bcf9fba6c0220f15c217, B2 2 04d4c79bf5e7f6c38d92e28365fefd8c822913c68e8ba5c79c37598f530d013f, A3 2 (digest as the file holds it, copied into your answer), B3 2 (same), total 40. A different count or digest, or a refusal: STOP.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py ids --kept-dir <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1 --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT --expect A1=2724f229ff6e43ed8010897ba89cdcf4fc952dff41214c8b74fafc910716b688 --expect B1=10d92e21012b99d7a446a15ffa303ab014873eec91e78f73d95f590ab6fc395f --expect A2=40e2c7a72ccca1789e1cb1d663f39ba34506afe837b2bcf9fba6c0220f15c217 --expect B2=04d4c79bf5e7f6c38d92e28365fefd8c822913c68e8ba5c79c37598f530d013f
```

5. Select the 40 in the counting folder. A refusal or a non-zero exit: STOP, do not run it again, and do not remove anything it made.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py select
```

6. Count (unpaid: no call, no key, no file written; counts, ids and USD only, so do not copy its item id lines into your answer). A non-zero exit: record it and its last line, do not run it again, and STOP after step 9.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT
```

7. Plan every batch. batch_plan.py plan takes the counting folder's per-item figures in the order of step 4 and applies the batch rule fixed before any reply: first fit in order, the fewest contiguous batches whose three pass caps (round 1, round 2, settlement; each the per-item worst-case figures summed, 0.00005 USD an item added, rounded up to the cent) add up to at most 4.99 USD. It writes your plan file `<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\batch_plan.json` (ids inside; do not open or print it) and prints per batch only: the batch number, items, rows, the item list digest, the three pass caps and their sum, the deadlines and the refusal ceiling. A refusal: STOP.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py plan --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT --count <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py --out <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\batch_plan.json
```

8. Write batch 1 into its launch folder (the ten keys listed above, from the plan file; it refuses if any of them is already filled):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py write --plan <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\batch_plan.json --batch 1 --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_B1
```

9. Select batch 1. A refusal or a non-zero exit: STOP, do not run it again, and do not remove anything it made. Then status.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_B1\launch.py select
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_B1\launch.py status
```

10. Read `inputs\select_summary.json` in the batch 1 folder (do not edit it), and the counting folder's `inputs\select_summary.json`.

11. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\S_GENLABEL2_V2VAL1_B1_SELECT.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `tools_sha256_ok`, and
- `ids_lines`: the six per-file lines and the total line of step 4 as printed (step, count, digest; no id);
- `count`: `exit_code`, `last_line`, and `totals` (rows, prompt characters, worst-case USD per pass and in total, as the script prints them, no item id);
- `plan_lines`: every line of step 7 as printed (no item id);
- `batch_count` and, per batch, `items`, `rows`, `item_ids_sha256`, `caps` (round 1, round 2, settlement, sum);
- `label_v2val1_b1`: `select_exit_code`, `select_refusal` (or null), `select_lines` (counts, digests, fixed names), `status_lines`, and `summary` from the batch 1 select_summary.json, only the keys `schema`, `set`, `item_set`, `items`, `positions`, `items_by_source`, `assembled_by_source`, `selection`, `handback_sha256`, `item_ids_sha256`, `batch_size`, `dev_sheets_sha256`, `pinned` and `commit`, values as they are (leave out `item_ids` and `sources` paths); from the counting folder's summary only `items`, `positions`, `items_by_source`, `assembled_by_source`, `dev_sheets_sha256`.
Expected: set v2val_1, item_set validation, selection item_ids, the counting folder's items 40 and positions equal to the plan's rows summed, batch 1's `positions` equal to the plan's rows for batch 1, `item_ids_sha256` equal to the plan's, `dev_items` pinned after the first select. If batch 1's item_ids_sha256 or positions differ from the plan: STOP. Nothing else: no id, sheet, statement, party name, sentence or other text, no key, no seed value.

STOP. Report in your answer only: result, the step you stopped at if any, the select exit code and the count exit code. Do not run preflight, label or settle, and do not select any other batch.

(Lead, before sending: see GEN_LABEL2_V2VAL1_NOTES_DRAFT.md, "Before the select". Both launch folders hold the five files only, the four .py files byte-identical to external/s05/GEN_LABEL2 (launch.py 943d2ab1, api_sender.py eb7b91ff, lead_steps.py aeffda0f, test_launch.py 0a594534), no item_ids key, no inputs folder, no RUN_STARTED.json; the counting folder's step_cap_usd and pass caps stay TO_FILL so its preflight refuses and it never runs a paid step. The batch 1 select is unpaid.)
