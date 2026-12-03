# REQUEST_ROLE_S_GENLABEL2_STEP1_SELECT

You are role S. Step GENLABEL2_STEP1_SELECT, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief, build, sheet or reply text. Your answers hold counts, digests, item ids and fixed names only.

GEN_LABEL2 step 1 is a 6-item labelling cost step on v2dev_1 (D-1091). This session selects the 6 items your list named (S_GENLABEL2_STEP1_ITEMS.json, item_ids_sha256 TO BE FILLED AT FINAL), in that order, from the three generation hand-backs (GEN_API7_PILOT, GEN_API8_MAIN, GEN_API9_MAIN) and their set folders, and writes the label sheets (no answer field, no generator field). It uses the clone `TO BE FILLED AT FINAL` (a role S clone at the bound commit TO BE FILLED AT FINAL, which holds the labeller template of wed/label1-config 35a42cb6; do not touch it). Its launch folder was put there by the lead: `TO BE FILLED AT FINAL` (proposed `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_STEP1`; launch.py, api_sender.py, lead_steps.py, test_launch.py, run_values.json, with item_ids, batch_size 6, set, sources and prereg_rel filled). Do not edit any file in them.

1. Make the folder (it must not exist yet; if the command says it exists, STOP; if a parent is missing, make it with its parent):

```
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_STEP1\work
```

2. Check the clone. The first command must print exactly the bound commit (TO BE FILLED AT FINAL, 40 hex characters); the second must print nothing at all. Any other result: STOP.

```
git -C TO_BE_FILLED_CLONE rev-parse HEAD
git -C TO_BE_FILLED_CLONE status --porcelain --untracked-files=all
```

3. Select the 6 items. A refusal or a non-zero exit: STOP, do not run it again, and do not remove anything it made.

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py select
```

4. Status:

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py status
```

5. Read the `inputs\select_summary.json` file the select made in the launch folder (do not edit it).

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENLABEL2_STEP1_SELECT.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, a `label_step1` object holding `select_exit_code`, `select_refusal` (or null), `select_lines` (only counts, digests, fixed names), `status_lines`, and `summary`: from select_summary.json only the keys `schema`, `set`, `item_set`, `items`, `positions`, `items_by_source`, `assembled_by_source`, `sources`, `selection`, `handback_sha256`, `item_ids`, `item_ids_sha256`, `batch_size`, `dev_sheets_sha256`, `pinned` and `commit`, values as they are. Nothing else: no sheet, statement, party name, sentence or other text, no key, no seed value.

STOP. Report in your answer only: result, the step you stopped at if any, and the select exit code. Do not run preflight, label or settle.

(Lead: before sending, replace every TO BE FILLED AT FINAL and the two placeholders TO_BE_FILLED_CLONE and TO_BE_FILLED_LAUNCH_DIR with the real values, and check that run_values.json item_ids is the list of S_GENLABEL2_STEP1_ITEMS.json, its SHA-256 equal to that file's item_ids_sha256.)
