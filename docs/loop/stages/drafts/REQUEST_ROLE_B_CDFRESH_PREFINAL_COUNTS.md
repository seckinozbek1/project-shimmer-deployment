# REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS (DRAFT, not placed, not started)

Written 2026-12-02 18:08 +0300 by a lead helper under D-1214 (points 1, 6 and 7), for
docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md TO_FILL 8 and sections 12.1, 12.6 and 12.7. Modelled on
REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET.md (worked, hand-back 17:31). Unpaid: no model call, no API call, no rented
machine, no network. Counts, key names, yes or no, and digests only. No reply of this set exists and none is read:
the rows asked about are stored rows of the earlier np_cd reading (NEWPOOLS fresh60), already scored.

id: REQ-CDFRESH-PREFINAL-COUNTS-20261202
written: TO_FILL (the lead writes the time from Get-Date in the same command that places the file)
answer_by: TO_FILL (the lead writes it from Get-Date when placing, one hour later; the prereg's FINAL waits for this)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_PREFINAL_COUNTS\ACK-REQ-CDFRESH-PREFINAL-COUNTS-20261202.md` (one line: "taken" and the time from your own clock) before step 0.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with
`&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an
absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call,
never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes)
or one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal text to
`_xfer\B_to_lead_dev\CDFRESH_PREFINAL_COUNTS\BLOCKED.md` and stop.

You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each step as written, one at a time. Do not print,
list or copy any item or document id, any document text, label, gold, key, reply or prompt text, anywhere (screen,
log, result, `_xfer`). Your answer carries key names, counts, yes or no, file paths inside the repository, and
SHA-256 digests only. Copy every hash from this request character by character.

Context: the ContraDoc near-copy run reads three arms on the first N (20 or 40) of `cd_fresh_60`. Two lead scripts
read your rows: benchmark/baselines/cd_fresh_paired.py and cd_fresh_classes.py. They need to know, before the
pre-registration is FINAL, which keys the rows carry, whether a document with no answer gets a row, how the first N
split by tier, and whether the three arms offer the same "not sure" option.

Bound commit: e9cccd28 (full id e9cccd287d64a628b7b1bc546bc901fdcb00941c), the one you fetched as
`refs/remotes/lead/beta-freeze-2` in your code store. Read files from a detached worktree of it; change no ref.

## Steps

0. Checks (any difference: STOP, write BLOCKED.md, answer nothing):
   - `git -C <your code store> rev-parse refs/remotes/lead/beta-freeze-2` prints e9cccd287d64a628b7b1bc546bc901fdcb00941c.
   - `_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\CDFRESH_CLOUD_SUBSET_DONE.json` exists and
     `MANIFEST_CDFRESH_CLOUD_SUBSET.json` beside it has SHA-256
     603ee7921364a27b9dab8ed65406499292cb624f5da9a3d9dd346aa07aa3c518.
   - `_xfer\B_to_lead_dev\CDFRESH_PREFINAL_COUNTS\CDFRESH_PREFINAL_COUNTS_DONE.json` does not exist.
1. Local rows (rows_capture.py, pinned by its SHA-256 prefix 54b7d954; report the full SHA-256 you find).
   Take the np_cd rows file rows_capture.py wrote for the NEWPOOLS fresh60 reading (the one your NEWPOOLS_AFTER
   hand-back used). Report, counts only:
   - the full SHA-256 of rows_capture.py you ran and of the rows file;
   - the sorted list of key names that appear on the rows (names only, never a value), and for each key the count of
     rows carrying it;
   - whether every row carries a key `reading` (yes or no, and the count with and without), and if it does, whether
     its value equals the reading name `np_cd` on every row (yes or no; never print other values);
   - per arm (the arm key values are names like d_quote_fallback, b_b1, a_shimmer, c_fallback: you may print arm
     names): the row count, the count of distinct documents, and the set's document count (60);
   - documents with no answer: per arm, the count of rows whose `reason` is `missing`, and the count of set documents
     that have no row at all in that arm. Say in one line whether rows_capture writes a row for a document that has
     no run or no reply (yes, with reason ...; or no, the document is absent), from its code at the SHA-256 above.
2. Cloud rows. If you hold a cloud rows file written by any `cloud_rows_capture.py` for np_cd (or any ContraDoc
   reading), report for it: the full SHA-256 of the capture script and of the rows file, the sorted key names with the
   count of rows carrying each, whether every row carries `benchmark` (yes or no, counts), whether its value equals
   the reading name on every row (yes or no), and whether a document with no answer has a row (count of rows with
   outcome F, count of set documents with no row). If you hold none, write "no ContraDoc cloud rows file held".
3. Tier make-up of the first N (from your draw records and your own key; counts only, no id):
   - first20 (`cd_fresh_60_01` to `_20`): documents per tier (0, 1, 2), and per tier the positive and negative counts;
   - first40 (`_01` to `_40`): the same.
   Check: the class totals equal 16 and 4 (first20) and 34 and 6 (first40), your counts of 17:31; STOP if not.
4. The not-sure option of each arm at e9cccd28, from the pinned prompts only (never a reply). For each source below,
   report: the repository path of the file and the key or field holding the option list, `present` (yes or no: does
   the prompt offer a "not sure", "cannot tell", abstain or equivalent answer option among its allowed answers), and
   when present the SHA-256 of the exact option wording (UTF-8, the option string as written, no quotes, no trailing
   newline) and its character count. Do not print the wording.
   - B3: the prompt whose answer becomes the document's binary label in the B3 arm on these ContraDoc bundles, as
     staged in a `cd_fresh_60` bundle's workload at e9cccd28 (name the file inside the bundle, not its content). If B3
     has more than one such prompt, report each.
   - B1: the b1 form, `benchmark/baselines/b1_prompt.json` at e9cccd28 (LF SHA-256 of the file expected
     25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd; report the one you find), the ContraDoc
     prompt's answer options.
   - cloud: the judge_reason prompts of `cloud\cd_fresh_60_first20\b1_prompts.json` (SHA-256
     9075d316982f8dfd7c31681f7778ca72c3e840f4e43c63334c34e6d55b993f37) and of `cloud\cd_fresh_60_first40\b1_prompts.json`
     (e00538bb0cb3c28faf79e0b1808e4785c5149f6a24b83549d445f17f4d4b7e57): the answer options of the judge_reason group;
     say whether every judge_reason prompt in each file carries the same option set (yes or no, and the count of
     distinct option-set digests).
   Then one line: do the three sources offer the same not-sure option (same digest), yes or no.
5. Deliver to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_PREFINAL_COUNTS\`:
   - `CDFRESH_PREFINAL_COUNTS.json`: `{"commit": "e9cccd28", "local_rows": {...step 1...}, "cloud_rows": {...step 2 or
     "none held"...}, "tiers": {"cd_fresh_60_first20": {"0": {"positive": n, "negative": n}, "1": {...}, "2": {...}},
     "cd_fresh_60_first40": {...}}, "not_sure": {"B3": [{"path", "field", "present", "option_sha256", "chars"}],
     "B1": {...}, "cloud": {"cd_fresh_60_first20": {...}, "cd_fresh_60_first40": {...}}, "same_everywhere": true or
     false}}`;
   - `CDFRESH_PREFINAL_COUNTS_RESULT.md`: the step 0 to 4 results in plain lines;
   - last, `CDFRESH_PREFINAL_COUNTS_DONE.json` beside the folder: `{"status": "DONE", "counts_sha256": "<SHA-256 of
     CDFRESH_PREFINAL_COUNTS.json>"}`.
   - Keep every id, key, label and prompt text in your sealed pool. Never put any of them into `_xfer`.
6. Looks: none of this is a look at the cd_fresh_60 set (no reply of it exists). Report, then STOP.

---

## Notes for the lead (not part of what role B reads; delete before placing)

Placing (after the lead's word that this request goes; nothing here is placed or started by the helper that wrote
it): copy this request, notes removed, to `_xfer\lead_to_B\cdfresh_prefinal_counts\`; add
`start_b_cdfresh_prefinal_counts.cmd` (text below, written with CRLF line ends) to docs/loop/private/role_starts/ and
to ALLOWED_STARTS.json; start through tools/loop/role_starter.py (allow-listed, role_start_check PASS, at most two
role starts at once). Write `written` and `answer_by` from Get-Date in the placing command.

After the hand-back (all unpaid), write into the prereg before FINAL:
1. Step 1 and 2 answers into 12.1: if the local rows carry no `reading`, cd_fresh_paired.py and cd_fresh_classes.py
   take it from --reading (already built and proven); if rows are absent for documents with no answer, role B lists
   them in --missing-* or --never-run-*, else they carry reason missing (F).
2. Step 3 into 12.7 (the tier make-up beside every figure) and the tier split of cd_fresh_classes.py.
3. Step 4 into 12.6: the forms and digests; role B passes them as --not-sure-forms ({"B3", "B1", "cloud"}: present,
   option_sha256); where they differ, the line beside the budgeted accuracy says so.

Start file text (`docs/loop/private/role_starts/start_b_cdfresh_prefinal_counts.cmd`, modelled on
start_b_cdfresh_cloud_subset.cmd; KMP_DUPLICATE_LIB_OK because reading the bound tree may import torch):

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_cdfresh_prefinal_counts_guard.txt"
rem Role B session CDFRESH_PREFINAL_COUNTS (D-1214 points 1, 6 and 7; CONTRADOC_FRESH_PREREG_20261202.md TO_FILL 8): key names and counts of the stored np_cd rows, the tier make-up of cd_fresh_60_first20 and _first40, each arm's not-sure option at e9cccd28 as present or absent with its digest; counts and digests only; unpaid, no model call, no network.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\cdfresh_prefinal_counts\REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_cdfresh_prefinal_counts_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\CDFRESH_CLOUD_SUBSET_DONE.json (echo CDFRESH_CLOUD_SUBSET hand-back missing: stop & echo %DATE% %TIME% CDFRESH_CLOUD_SUBSET hand-back missing>>"%~dp0b_cdfresh_prefinal_counts_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\CDFRESH_PREFINAL_COUNTS\CDFRESH_PREFINAL_COUNTS_DONE.json (echo CDFRESH_PREFINAL_COUNTS DONE exists already: stop & echo %DATE% %TIME% CDFRESH_PREFINAL_COUNTS DONE exists already>>"%~dp0b_cdfresh_prefinal_counts_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_cdfresh_prefinal_counts_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_prefinal_counts\REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_CDFRESH_PREFINAL_COUNTS.json" 2> "%~dp0session_err_B_CDFRESH_PREFINAL_COUNTS.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_cdfresh_prefinal_counts_exit.txt"
```
