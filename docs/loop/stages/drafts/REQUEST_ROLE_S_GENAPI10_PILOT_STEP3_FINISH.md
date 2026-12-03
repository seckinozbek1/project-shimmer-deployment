# REQUEST_ROLE_S_GENAPI10_PILOT_STEP3_FINISH

You are role S. Step GEN_API10_PILOT_STEP3_FINISH, unpaid: no API call, no key read. start_s_genapi10_pilot_step3_generate.cmd has ended and left the intent and spend lines files. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts and fixed names only.

The launch folder is `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP3`. Do not edit any file in it. Each of the commands below runs once; a refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

1. Show the state before you start (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP3\launch.py status
```

2. Assemble the six finished items of v2pilot_1 from the saved replies (validate and assemble, no API call):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP3\launch.py assemble
```

Its last line reads `assemble: <x> of <n> items accepted with their provenance rows; rejected: <...>`. After `rejected:` it lists one entry per item not assembled, separated by `; `, each either `rejected: 1 problem (reply_form:<code>)` or `rejected: <k> problem(s): <code> <count>, <code> <count>, ...` (or the word `none`). Keep that line's counts for step 5: the number of items not assembled, and for each reason code the number of not-assembled items that name it and the sum of its counts over them. Codes and numbers only; nothing else from the line.

3. Measure. This writes the hand-back `S_GEN_API10_PILOT_STEP3_V2_HANDBACK.json` and the spend lines file to `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT`. A run that was stopped (the second abandonment, cap, provider refusal ceiling, the cards running out, deadline, deprecated model) is not a measurement: if measure refuses for that reason, STOP and report its exit code only.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP3\launch.py measure
```

4. Show the state after (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP3\launch.py status
```

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI10_PILOT_STEP3_FINISH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step` (a number or null), `assemble_exit_code` and `measure_exit_code` (integers or null), `status_lines_after` (the status lines exactly as printed), and `not_assembled` (null if assemble did not end with exit 0): an object with `items` (the number of items not assembled, from step 2's line), `by_reason_items` (a map from each reason code to the number of not-assembled items that name it) and `by_reason_problems` (a map from each reason code to the sum of its counts over those items; a `reply_form:<code>` entry counts 1 under the code `reply_form:<code>`). Reason codes are the short names exactly as printed before each count; no other text from the line. Counts and fixed names only; do not copy any other figure from the hand-back into your answer, the lead reads the hand-back itself.

STOP. Report in your answer only: result, the step number you stopped at if any, and the two exit codes. Do not run generate, preflight or select.
