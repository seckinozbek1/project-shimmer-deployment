# REQUEST_ROLE_S_GENAPI9_MAIN_FINISH

You are role S. Step GEN_API9_MAIN_FINISH, unpaid: no API call, no key read. start_s_genapi9_main_generate.cmd has ended and left the intent and spend lines files. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts and fixed names only.

The launch folder is `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN`. Do not edit any file in it. Each of the commands below runs once; a refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

1. Show the state before you start (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\launch.py status
```

2. Assemble the eighteen finished items from the saved replies (validate and assemble, no API call):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\launch.py assemble
```

3. Measure. This writes the hand-back `S_GEN_API9_MAIN_V2_HANDBACK.json` and the spend lines file to `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT`. A run that was stopped (cap, provider refusal, deadline, deprecated model) is not a measurement: if measure refuses for that reason, STOP and report its exit code only.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\launch.py measure
```

4. Show the state after (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\launch.py status
```

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI9_MAIN_FINISH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step` (a number or null), `assemble_exit_code` and `measure_exit_code` (integers or null), and `status_lines_after` (the seven status lines exactly as printed). Counts and fixed names only; do not copy any figure from the hand-back into your answer, the lead reads the hand-back itself.

STOP. Report in your answer only: result, the step number you stopped at if any, and the two exit codes. Do not run generate, preflight or select.
