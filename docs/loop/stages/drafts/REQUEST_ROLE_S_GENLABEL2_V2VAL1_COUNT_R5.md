# REQUEST_ROLE_S_GENLABEL2_V2VAL1_COUNT_R5 (lead, 30 Nov 2026; unpaid; D-1118; fifth try of the counting step: the 10:38 try stopped at the count because the sheets digest was not yet pinned)

You are role S. Step GENLABEL2_V2VAL1_COUNT_R5, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time; put every path in double quotes (Git Bash strips unquoted backslashes). Do not open, print or copy any card, sheet, statement, label or reply text, and do not print an item id: your answer holds counts, digests, fixed names and USD figures only.

Where it stands: the 10:26 try (COUNT_R3) checked the 40 kept ids in the counting folder's run_values.json (count 40, digest da40d1cf...) and selected them (exit 0, 40 items, 535 statements, sheets digest 00c44cd1...). Its count step ran the old count_booking.py, which counts a fixed pilot folder and ignored the folder given; fit then refused, as it should. Nothing was paid. This try counts the counting folder with count_booking2.py, a script placed inside that folder, and fits the batches. Do not run write, select, preflight, label or settle.

1. Check the files. Each SHA-256 must equal the value given; a missing file or a different value: STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\count_booking2.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py" SHA256
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" SHA256
```

Expected, in this order: count_booking2.py 34541cdc15447eb9025a2e32d6d8564da940a3b634833e58e228ce52cc065d75; launch.py 30ba2efa29c6c454b5d4bdb438fc0f8670adeb624d8880d0eb67eb7f1d86d530; batch_plan.py 82d1e7beb9e2ab2f1a1aac67e0029019237c6faa461eeb182b83b1fc44d2c23a.

2. Check the working copy and the ids. The first must print exactly 2a23674dce440d46070866756600db45915a0005, the second nothing at all, the third a line starting "check ok: count 40 sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc". Any other result: STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" rev-parse HEAD
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" status --porcelain --untracked-files=all
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" check --run-values "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\run_values.json" --expect-sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc --expect-count 40
```

3. Status of the counting folder: select and sheets must say present, everything else absent. Otherwise STOP.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\launch.py" status
```

3b. Pin the sheets digest the 10:26 select printed into the counting folder's run_values.json (it changes only dev_sheets_sha256, and only while it is TO_FILL). It must print "pinned dev_sheets_sha256 00c44cd1baa7cc3e5dcdce36215ddce3be930ba64132607af3db04e3ceff55e4"; anything else: STOP.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" pin --run-values "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\run_values.json" --sheets-sha256 00c44cd1baa7cc3e5dcdce36215ddce3be930ba64132607af3db04e3ceff55e4
```

4. Count (unpaid: no call, no key, nothing written but the output file named here, which must not exist yet: if it exists, STOP). The output holds item lines with ids: it stays on your side and is never copied, quoted or opened by you for the answer. Record the exit code; a non-zero exit: record it and its last line, then STOP after step 6 without step 5.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT\count_booking2.py" "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_COUNT" > "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\count_output3.txt"
```

Then print only its "count:" lines (they hold no id):

```
grep "^count:" "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\count_output3.txt"
```

The first must read "count: 40 items, 535 rows, ..."; any other item or row count: STOP after step 6 without step 5.

5. Fit the batches (first fit in order, each batch's three pass caps summed at most 4.99 USD). It writes your plan file (ids inside; do not open or print it) and prints only counts, digests and USD figures. A refusal: STOP after step 6.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\batch_plan.py" fit --kept-dir "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1" --expect-count 40 --count-output "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\count_output3.txt" --out "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_V2VAL1_PLAN\batch_plan.json"
```

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\S_GENLABEL2_V2VAL1_COUNT_R5.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `tools_sha256_ok`, `head_equals_bound`, `clone_clean`, `check_lines`, `status_lines`, `pin_lines`, `count_exit_code`, `count_header_lines` (the "count:" lines of step 4 as printed), `fit_exit_code`, `fit_lines` (every line of step 5 as printed). Nothing else: no id, sheet, statement or text.

STOP. Report only: result, the step you stopped at if any, the count and fit exit codes.
