# REQUEST_ROLE_S_GENAPI10_PILOT_STEP4_SELECT

You are role S. Step GEN_API10_PILOT_STEP4_SELECT, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, digests and fixed names only.

GEN_API10 is the beta pilot set v2pilot_1 (D-1090), step 4: this session selects 8 cards, positions 37 to 44 (6 to finish plus 2 spares). There is NO draw on this select: the set's card folder `<USER_HOME>\local\shimmer-roles\S\work\keys\v2pilot_1` was drawn by your step 1 select (steps 1 to 3 used it) and its digest is pinned in run_values.json (folder_cards_sha256). The runner checks the folder against that digest, checks positions 1 to 36 against the digest over those 29 cards (earlier_cards_sha256), reads your v2dev_1 folder (not edited) and refuses if any card is shared between the two sets. Your seed base `<USER_HOME>\local\shimmer-roles\S\SEED_BASE.json` is read, never edited. Your earlier selects stand, and nothing in `<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP1` is touched. It uses your existing clone `<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt` (do not touch it). Its launch folder was put there by the lead: `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4` (launch.py, lead_steps.py, test_launch.py, run_values.json). Do not edit any file in them.

1. Make the folder (it must not exist yet; if the command says it exists, STOP; if a parent is missing, make it with its parent):

```
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work
```

2. Check the clone and the set folder. The first command must print exactly b7febf482866c34be40252ba5dcc931d49744ec7; the second must print nothing at all; the third must print True (the v2pilot_1 folder exists from step 1); the fourth must print 0 (no draw staging folder in the step 4 work folder). Any other result: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\work\keys\v2pilot_1').is_dir())"
py -3.12 -X utf8 -c "import pathlib; print(len(list(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work').glob('draw_staging_*'))))"
```

3. Select the step's cards (positions 37 to 44 of the existing folder, no draw). A refusal or a non-zero exit: STOP, do not run it again, and do not remove anything it made. If the select's output says the folder was drawn now (the words "drawn now" or "recorded UNPINNED"), that is a fault: STOP, do not run anything further, and report it.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4\launch.py select
```

4. Status:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4\launch.py status
```

5. Read the `inputs\draw_summary.json` file the select made (do not edit it). Its `folder_drawn` must be "existing" and its `folder_pinned` true; any other value: STOP (still write the answer file of step 6 with result "stop").

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI10_PILOT_STEP4_SELECT.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `set_folder_existed_before` (true or false, from step 4), `staging_folders_before` (the number from step 4), a `pilot_step4` object holding `select_exit_code`, `select_refusal` (or null), `select_lines` (only counts, digests, fixed names), `status_lines`, `folder_drawn` and `folder_pinned` (from draw_summary.json), and `digests`: from that step's draw_summary.json only the values whose key names end in `sha256`, `count`, `counts`, `cards`, `slots`, `fields`, `calls`, `bound`, `positions`, `status`, `schema`, `step`, `set`, `start`, `drawn`, `pinned`, `commit` or `config`, where the value is a number, a list of numbers, a boolean, a 40 or 64 character hexadecimal string, a short fixed name, or a map of such, key names and nesting kept. Nothing else: no card title, brief, party name, sentence, draw line or other text, no key, no seed value.

STOP. Report in your answer only: result, the step you stopped at if any, and the select exit code.
