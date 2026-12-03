# REQUEST_ROLE_B_ADAPTER_STEP1_FAILS

id: REQ-ADAPTER-STEP1-FAILS-20261202
written: 2026-12-02 13:30 +0300
answer_by: 2026-12-02 14:15 +0300 (the result; the first line of ACK within 10 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\ADAPTER_STEP1_FAILS\ACK-REQ-ADAPTER-STEP1-FAILS-20261202.md` (one line: "taken" and the time from your own clock) before step 1. Make that folder first with one `py -3.12 -c` call using `os.makedirs`; if it exists already and holds a DONE.json, STOP.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, and never use `cd`. Give every file as an absolute path with forward slashes (`C:/Users/...`). Never put an environment variable before a command (`VAR=x py ...` is refused). Nothing in this request imports torch, so no wrapper is needed: run your scripts as `py -3.12 -I -X utf8 <script> <args>`. To compute a SHA-256 use one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\ADAPTER_STEP1_FAILS\BLOCKED.md` and stop.

RUNS is `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_step1_read\runs_r2` (your round 2 copy of REQ-ADAPTER-STEP1-READ-20261202; read only here, never changed). WORK is a new empty folder of your own, `<USER_HOME>\local\shimmer-roles\B\adapter_step1_fails_work` (make it; if it exists and is not empty, STOP).

Written by a lead helper on 2 Dec 2026, modelled on REQUEST_ROLE_B_ADAPTER_STEP1_READ round 2. Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Do not open, print or search any reply, payload, prompt, context, label, gold row, key or per-item text, and never print a log line: scripts read named fields and count, you report counts, codes and digests only.

Purpose: D-1172. Adapter step 1 read "run not valid" in part because 4 of the 47 headline items (adev_006, adev_014, adev_035, adev_054) did not end exit 0 with integrity passed. This request says, for those 4 items only, how each ended: the exit code, the integrity reason codes, and the phase it reached. It changes no figure and applies no outcome word.

## Steps

1. RUNS must hold exactly the three folders `light-20261202T114148-3f9b5c67`, `light-20261202T114253-3f9b5c67`, `light-20261202T114358-3f9b5c67`, each with `results\run_results.json`. For each, print the SHA-256 of `run_results.json` and `status.json`; they must equal the digests your ADAPTER_STEP1_R2 hand-back printed, in that folder order: run_results.json 44f0d43c37837ca867840d338cc0bcac61667760cde424bcf2b404b768fc2eb4, 105994b23190a2c5e8868a03ba31a3511de91d5d7e5f5f5c8d6cbdaac708cb98, 0deed4f54ceae46c1826b5e501099d2b8611addf74152e1b127d91bdf5af4b1f; status.json 164b1dd34e6acbd3a7ab3a74218b6d514dde952a4aac19a0792d17ad3fae8c64, 8f0b9d1f18a5018a120f19fc43c49d8469f3b5deb599f448398c58508f7017b8, e1badaa036198cc0665220f5345013dac6e9b70ef0075bed42905d399bd838f0. Any difference or missing folder: STOP.
2. One small script of your own, written into WORK and run once, over the rows of the three `run_results.json` files for the 4 items above (rows have item, arm, exit_code, integrity_passed, reasons, seconds). For each of the 4 items print:
   - the folder it ran in, `arm`, `exit_code`, `integrity_passed`, `seconds` (rounded to whole seconds);
   - the reason codes: for each entry of `reasons`, only the text before the first ":" (cut to 80 characters), and the count of entries. Never print the text after a ":";
   - from `evidence\<item>\B3\result.json` (if present): `pipeline_exit_code`, `execution_integrity_passed`, `collection_and_teardown_pending`, the number of entries in `failed_backend_attempts`, and the reason codes of its `reasons` by the same cut;
   - from `evidence\<item>\B3\run\audit\run_completion.json` (if present): `state`, `reached_end`, `exit_code`, `error_type`;
   - the phase reached: the `phase` field of the last row of `evidence\<item>\B3\run\logs\model_telemetry.jsonl` that has a non-empty `phase` (read that one field only), and the count of telemetry rows whose `event` is `generation_failure` or `prompt_over_context` (counts per event name only);
   - whether `evidence\<item>\B3\run` exists. Write "absent" for any file that is not there.
   Then print, over the 4 items, a count per distinct reason code, per `state`, and per phase. Also print the same reason-code counts over the 43 items that ended exit 0 with integrity passed, as a comparison (counts only).
3. Hand back. Write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\ADAPTER_STEP1_FAILS\ADAPTER_STEP1_FAILS_RESULT.md` with: step 1 digests, the script's SHA-256, its command line and exit code, and every line it printed. Then `DONE.json`, written last: `{"status": "DONE", "items_read": N, "script_sha256": "<...>", "exit_code": N, "result_sha256": "<SHA-256 of ADAPTER_STEP1_FAILS_RESULT.md>"}`.

STOP. Report only: result, the exit code, the step you stopped at if any, and the counts and codes the script printed. Say nothing about why beyond the codes: the lead reads the cause.

## Notes for the lead (not part of what role B reads)

- Built 13:30 by a lead helper for D-1172 follow-up 1. The run_results and evidence field names were checked on the lead's own copy (external/s05/ADAPTER_LORA_20261201/shimmer_adapter_step1/light-*/results), names only: run_results rows {arm, exit_code, integrity_passed, item, reasons, seconds}; result.json {collection_and_teardown_pending, execution_integrity_passed, failed_backend_attempts, pipeline_exit_code, quality_claim, reasons}; run_completion.json {state, reached_end, exit_code, error_type, ...}.
- No new bundle and no wrapper: plain Python only, nothing imports torch.
- Start file: docs/loop/private/role_starts/start_b_adapter_step1_fails.cmd (not on ALLOWED_STARTS; needs a denetçiye line).
