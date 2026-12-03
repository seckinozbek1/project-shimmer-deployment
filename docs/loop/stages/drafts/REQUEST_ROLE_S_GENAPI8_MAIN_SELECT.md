# REQUEST_ROLE_S_GENAPI8_MAIN_SELECT

You are role S. Step GEN_API8_MAIN_SELECT, unpaid: no API call, no key read, no card drawn. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, digests and fixed names only.

GEN_API8 runs the main step again after the GEN_API7 main step stopped on position 10 (D-1088): positions 7 and 10 are skipped (provider-refused), and this session selects the MAIN step's 8 cards, positions 11 to 18 (6 to finish plus 2 spares); the runner checks that positions 8 and 9 are the GEN_API7 pilot's cards. Your GEN_API7 pilot select (S_GENAPI7_SELECT.json) stands. It uses your existing clone `<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt` (do not touch it). Its launch folder was put there by the lead: `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API8_MAIN` (launch.py, lead_steps.py, test_launch.py, run_values.json). Do not edit any file in them.

1. Make the folders (each must not exist yet; if a command says it exists, STOP; if a parent is missing, make it with its parent):

```
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_API8_MAIN\work
```

2. Check the clone. The first command must print exactly b7febf482866c34be40252ba5dcc931d49744ec7; the second must print nothing at all. Any other result: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
```

3. Select the main step's cards (positions 11 to 18). A refusal or a non-zero exit: STOP, do not run it again.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API8_MAIN\launch.py select
```

4. Status:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API8_MAIN\launch.py status
```

5. Read the `inputs\draw_summary.json` file the select made (do not edit it).

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI8_MAIN_SELECT.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, a `main` object holding `select_exit_code`, `select_refusal` (or null), `select_lines` (only counts, digests, fixed names), `status_lines`, and `digests`: from that step's draw_summary.json only the values whose key names end in `sha256`, `count`, `counts`, `slots`, `fields`, `calls`, `bound`, `positions`, `status`, `schema`, `step`, `set`, `commit` or `config`, where the value is a number, a list of numbers, a 40 or 64 character hexadecimal string, a short fixed name, or a map of such, key names and nesting kept. Nothing else: no card title, brief, party name, sentence or other text, no key.

STOP. Report in your answer only: result, the step you stopped at if any, and the select exit code.
