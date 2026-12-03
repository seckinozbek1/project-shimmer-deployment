# REQUEST_ROLE_S_GENLABEL2_STEP1_FINISH

You are role S. Step GENLABEL2_STEP1_FINISH, unpaid: no API call, no key read. The paid start file of GEN_LABEL2 step 1 (TO BE FILLED AT FINAL, proposed start_s_genlabel2_step1_label.cmd: preflight, label, settle) has ended and left the intent and spend lines files. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any sheet, statement, label or reply text. Your answers hold counts and fixed names only.

The launch folder is `TO BE FILLED AT FINAL` (proposed `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_STEP1`). Do not edit any file in it. Each of the commands below runs once; a refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

1. Show the state before you start (names and present or absent only; settle is absent when label stopped, and measure then refuses on its own):

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py status
```

2. Measure: the saved replies read back against their recorded digests, agreement computed in code over the headline base (the rows no annotator marked conditional in a round pass), the conditional rows counted apart. This writes the hand-back `S_GEN_LABEL2_HANDBACK.json` and the spend lines file `S_GEN_LABEL2_SPEND_LINES.jsonl` to the to_lead folder of run_values.json (TO BE FILLED AT FINAL, proposed `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT`). A run that was stopped (cap, deadline, refusal ceiling, deprecated model, a failed call) is not a measurement: if measure refuses for that reason, STOP and report its exit code only.

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py measure
```

3. The request for the later Fable review (written into the work folder, never sent):

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py fable-request
```

4. Show the state after (names and present or absent only):

```
py -3.12 -X utf8 TO_BE_FILLED_LAUNCH_DIR\launch.py status
```

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENLABEL2_STEP1_FINISH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step` (a number or null), `measure_exit_code` and `fable_request_exit_code` (integers or null), and `status_lines_before` and `status_lines_after` (the status lines exactly as printed). Counts and fixed names only; do not copy any figure from the hand-back or measure.json into your answer, the lead reads the hand-back itself.

STOP. Report in your answer only: result, the step number you stopped at if any, and the two exit codes. Do not run select, preflight, label or settle.

(Lead: before sending, replace every TO BE FILLED AT FINAL and the placeholder TO_BE_FILLED_LAUNCH_DIR with the real values.)
