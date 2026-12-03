# REQUEST_ROLE_S_V2VAL1_FINISH_A1 (template for every generation step: A1, B1, A2, B2, ...)

(DRAFT, lead helper, 30 Nov 2026. Lead: copy per step and fill A1, A, 18. Sent when that step's
start_s_genapi11_val_a1_generate.cmd has ended. The two halves of a wave finish in their own sessions.)

You are role S. Step V2VAL1_FINISH_A1, unpaid: no API call, no key read. The generate session of step A1 has ended and left its intent and spend lines files. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, positions and fixed names only.

Launch folder `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A1`; hand-back folder `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A`. Do not edit any file in the launch folder. Each command runs once; a refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

1. State before (names and present or absent only):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A1\launch.py status
```

2. Assemble the finished items from the saved replies (validate and assemble, no API call):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A1\launch.py assemble
```

3. Measure. This writes `S_GEN_API11_VAL_A1_V2_HANDBACK.json` and the spend lines file to the hand-back folder. A stopped run (abandon_stop, exhausted_stop, refusal ceiling, the cards running out, cap, deadline, deprecated model) is not a measurement: if measure refuses for that reason, STOP and report its exit code only.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A1\launch.py measure
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A1\launch.py status
```

4. The set rule count (fixed in the generation pre-registration before any reply): over every assembled v2val_1 item of all finished GEN_API11 steps so far (their hand-backs in both hand-back folders and their work folders' sets\v2val_1 builds), place each item at its card's position in the v2val_1 card folder (recorded seed order) and its structure from the card's `stratum` field. Per structure, the kept items are the first 10 assembled items in seed order. Count only; do not open any build's statement text.

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_V2VAL1_FINISH_A1.json` with the Write tool (do not overwrite an existing one): `result`, `stopped_at_step`, `assemble_exit_code`, `measure_exit_code`, `status_lines_after`, and `set_rule` holding, per structure, `assembled` (count over all steps so far), `kept` (at most 10), `kept_positions` (list), `short` (10 minus kept), and for this step `assembled_positions`, `not_assembled_positions`, `abandoned_positions`, `not_started_positions`. Write also, to `<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json`, the kept item ids of this step in seed order (ids only, never seeds) and give the lead only that file's SHA-256 and the id list digest (ids one per line, each ended by LF, UTF-8), field `kept_ids_A1_sha256`. Do not copy any figure of the hand-back into your answer, and nothing naming key status, fates, stances, classes, labels or text.

STOP. Report in your answer only: result, the step you stopped at if any, and the two exit codes. Do not run generate, preflight or select.

(Lead: the kept item ids are what the label batches take (label prereg section 1). The ids are not a key; they go into the label pre-registration, as the pilot's did. If D2(a) decides the lead may not read the route figures (a) to (d), read only `complete`, the spend line and the counts of step 5.)
