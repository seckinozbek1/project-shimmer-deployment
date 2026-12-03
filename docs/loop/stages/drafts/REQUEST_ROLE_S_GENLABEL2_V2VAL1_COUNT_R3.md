# REQUEST_ROLE_S_GENLABEL2_V2VAL1_COUNT_R3 (third retry: the 10:09 try wrote and checked the ids, then select refused on the GEN_API11 hand-back form; before that, the second retry: the 10:06 try also stopped at step 4 (KEPT_IDS_A1.json is a bare list); the first try at 10:01 stopped at step 4 with nothing selected; lead, 30 Nov 2026; unpaid; D-1118; replaces steps 4, 7 and 8 of the old draft REQUEST_ROLE_S_GENLABEL2_V2VAL1_B1_SELECT_DRAFT.md, which stays as it is)

You are role S. Step GENLABEL2_V2VAL1_COUNT_R3, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Every path below is in double quotes: keep the double quotes (Git Bash strips unquoted backslashes). Do not open, print or copy any card, brief, build, sheet, label or reply text, and do not print or write an item id anywhere that leaves your side: your answer holds counts, digests, USD figures and fixed names only (D-1108: the lead reads no v2val_1 key, label or figure before the development bar is written; D-1118: the item ids stay on role S's side).

GEN_LABEL2 labels the 40 kept items of v2val_1 (the six generation steps a1, b1, a2, b2, a3, b3 are finished). This session (1) writes the ordered list of the 40 kept ids into the counting launch folder's run_values.json from your own sealed KEPT_IDS files, (2) selects and counts all 40 (no paid step runs from the counting folder), and (3) fits the batches by the batch rule. It uses the working copy "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" (at 2a23674dce440d46070866756600db45915a0005; do not touch it).

The lead put there:
- the counting launch folder "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT" with launch.py, api_sender.py, lead_steps.py, test_launch.py and run_values.json (set v2val_1, the six sources gen_api11_val_a1, b1, a2, b2, a3, b3 in that order, prereg_rel, commit, work_dir, launch_dir, to_lead_dir, dev_items 40, batch_size 40; NO item_ids key; every other value TO_FILL, so its preflight refuses and it never runs a paid step);
- the helper "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py";
- the counting script "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py".

batch_plan.py write adds exactly item_ids (and checks dev_items and batch_size against the batch count) to the run_values.json it is given and nothing else. Do not edit any file by hand. The pilot folders and every other launch folder stay as they are.

1. Check the helper files. Each SHA-256 must equal the value given, and a missing file or a different value is a STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\api_sender.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\lead_steps.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\test_launch.py" SHA256
```

Expected, in this order: batch_plan.py cc86de860ecdb17ad02e5a227b5974aa2e55cec638ff51cdb3d933f38e64b97d; count_booking.py c0917e53879511667b62320b1da182c75642bcd635dd72748acffa8cdb6f79f7; launch.py 30ba2efa29c6c454b5d4bdb438fc0f8670adeb624d8880d0eb67eb7f1d86d530; api_sender.py eb7b91ff529bee10d767c89ee24aa953886058fb509c6eb500b489e72d918dc9; lead_steps.py aeffda0f090c18b13a75594b2c4af10d0799d47c53fd89c8980770f1fcec03d7; test_launch.py 59e0c1f5816b828838ee8488a206a6754a0395e97283c8273b3f1f5e0f266861.

2. The folders "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_COUNT\work", "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN" and "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\COUNT" were made by the first try: do not make them again. If one is missing, STOP. The PLAN folder must not yet hold count_output.txt or batch_plan.json; if it does, STOP.

3. Check the working copy. The first must print exactly 2a23674dce440d46070866756600db45915a0005; the second nothing at all. Any other result: STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" rev-parse HEAD
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" status --porcelain --untracked-files=all
```

4. Write the ordered list of the 40 kept ids into the counting folder's run_values.json (from your sealed KEPT_IDS files in the folder given, in the order the helper reads them, with their digests checked; it prints counts and digests, never an id), then check the file. `write` printing a refusal, or `check` not printing success: STOP and do not run either again.

```
(Not run again: the 10:09 try ran write, which printed "batch 1: count 40 sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc written". A second write refuses. Run only the check below; record write_lines as ["done by the 10:09 try"].)
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" check --run-values "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\run_values.json" --expect-sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc --expect-count 40
```

The check must confirm 40 ids with the item list digest da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc. A different count or digest: STOP.

5. Select the 40 in the counting folder, then status. A refusal or a non-zero exit of select: STOP after recording its exit code and lines (counts, digests and fixed names only), do not run it again, do not remove anything it made, and do not run steps 6 and 7.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py" select
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py" status
```

6. Count (unpaid: no call, no key, nothing written but the output file named here). The output holds item lines with ids: it stays on your side in the file below and is never copied, quoted or opened by you for the answer. Record the exit code. A non-zero exit: record it and STOP after step 8 without step 7.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_COUNT\count_booking.py" "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT" > "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\count_output.txt"
```

7. Fit the batches by the batch rule (first fit in order, the fewest contiguous batches within the step cap). It writes your plan file (ids inside; do not open or print it) and prints per batch only counts, digests and USD figures. A refusal: STOP.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" fit --kept-dir "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1" --expect-count 40 --count-output "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\count_output.txt" --out "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\batch_plan.json"
```

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\S_GENLABEL2_V2VAL1_COUNT_R3.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `tools_sha256_ok`, `head_equals_bound`, `clone_clean`, `check_ok` (step 4's check passed with the digest and count above), and
- `write_lines` and `check_lines`: every line of step 4 as printed (counts and digests, no id);
- `select_exit_code`, `select_lines` (as printed: counts, digests, fixed names) and `status_lines`;
- `count_exit_code` and `count_header_lines`: only the lines of the count script's output that start with "count:" (header lines), copied as printed; no item line;
- `fit_lines`: every line of step 7 as printed (no id).
Nothing else: no id, sheet, statement, party name, sentence or other text, no key, no seed value, and nothing from count_output.txt or batch_plan.json.

STOP. Report in your answer only: result, the step you stopped at if any, the select exit code and the count exit code. Do not run preflight, label or settle, do not select any other batch, and do not copy count_output.txt or batch_plan.json anywhere.

(Lead, retry: the helper now reads a KEPT_IDS file with a byte-order mark and, when a file has another shape, names its top-level keys in the refusal (never an id). If step 4 refuses again, copy the refusal line exactly into write_lines and STOP.)
(Lead, second retry: the helper also reads a KEPT_IDS file that is a bare list of ids, as the earlier finish steps wrote them; the step is the file name.)
(Lead, third retry: launch.py now reads a GEN_API11 hand-back, whose measure has no b_items_assembled, by its assembled count (the sum of measure by_structure assembled), the build-count check unchanged; test_launch.py PASS 31 of 31. The PLAN folder holds no file yet, the COUNT folder no inputs folder: if either is not so, STOP.)
