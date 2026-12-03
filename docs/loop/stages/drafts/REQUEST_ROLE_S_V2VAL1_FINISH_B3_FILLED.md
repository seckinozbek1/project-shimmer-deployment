# REQUEST_ROLE_S_V2VAL1_FINISH_B3

(Lead, 30 Nov 2026. Sent when start_s_genapi11_val_b3_generate.cmd has ended. Step 4 uses the kept-ids tool that wrote KEPT_IDS_B1.)

You are role S. Step V2VAL1_FINISH_B3, unpaid: no API call, no key read. The generate session of step B3 has ended and left its intent and spend lines files. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, positions and fixed names only.

Launch folder `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3`; hand-back folder `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B`. Do not edit any file in the launch folder. Each command runs once; a refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

1. State before (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3\launch.py status
```

2. Assemble the finished items from the saved replies (validate and assemble, no API call):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3\launch.py assemble
```

3. Measure. This writes `S_GEN_API11_VAL_B3_V2_HANDBACK.json` and the spend lines file to the hand-back folder. A stopped run (abandon_stop, exhausted_stop, refusal ceiling, the cards running out, cap, deadline, deprecated model) is not a measurement: if measure refuses for that reason, STOP and report its exit code only.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3\launch.py measure
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3\launch.py status
```

4. The set rule and this step's kept ids (fixed in the generation pre-registration before any reply), over every finished step so far (A1, B1, A2, B2, A3 and B3), through the kept-ids tool (SHA-256 c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d; check it first with `certutil -hashfile <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py SHA256`, a different value or a missing file is a STOP). The answer S_V2VAL1_KEPT_IDS_A3.json (hand-back folder GEN_API11_VAL_A) must exist with result done before step 4; otherwise STOP at step 4 and say so. Then run:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B3 --assembled A1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\assembled.json --assembled B1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\assembled.json --assembled A2=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\assembled.json --assembled B2=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\assembled.json --assembled A3=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\assembled.json --assembled B3=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B3\work\assembled.json --write B3 --out <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1
```

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_V2VAL1_FINISH_B3.json` with the Write tool (do not overwrite an existing one): `result` (complete or stopped), `stopped_at_step`, `assemble_exit_code`, `measure_exit_code`, `status_lines_after`, `tool_sha256_ok`, and from step 4's printed line only `set_rule`, `kept_count`, `kept_positions`, `kept_ids_file_sha256` (as `kept_ids_B3_file_sha256`) and `kept_ids_sha256` (as `kept_ids_B3_sha256`). Do not copy any figure of the hand-back into your answer, and nothing naming key status, fates, stances, classes, labels or text.

STOP. Report in your answer only: result, the step you stopped at if any, and the two exit codes. Do not run generate, preflight or select.
