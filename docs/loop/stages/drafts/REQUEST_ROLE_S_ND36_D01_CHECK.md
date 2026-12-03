# REQUEST_ROLE_S_ND36_D01_CHECK (lead, 3 Dec 2026; dev36 re-run with the new Shimmer, the d01 check step (ii), launch steps NEG_DEV36_NEWSHIMMER_LAUNCH_STEPS_20261203.md section 7 and ND36_RUN_SEQUENCE steps 4 and 6; prereg NEG_DEV36_NEWSHIMMER_PREREG_20261203.md section 8, P7; D-1249, D-1255)

DRAFT, not placed. The place script place_nd36_d01_check.py fills the copy manifest digest and the pass counts, stamps
written and answer_by (written + 45 minutes) from the clock, and cuts this file at its lead notes.

written: 2026-12-03 00:00 +0300
answer_by: 2026-12-03 00:45 +0300

You are role S. Step ND36_D01_CHECK, unpaid: no API call, no key read by you, no model call, no network. Read
ROLE_S.md first and keep its rules. Do not open, print or copy any card, item, prompt, label, key, reply or answer
text. Your answers hold counts, exit codes, digests and fixed names only. No item id, prompt text or answer goes back.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded, not retried.

Purpose: the d01 chunk of the dev36 re-run came back. Read its pass into answers with the TIP code you built the
prompts with (your tree S\trees\ND36\wt at 814ce7f8dbe481c82f91e936f03611106054df30 and your own
ND36_d01_prompts.json), and check that every position retry the pass asked for came back with a reply.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK`: the d01 pass folder
`ndev36` (TO_FILL_PASS_FILES files, TO_FILL_PASS_BYTES bytes, copied unopened), its `COPY_MANIFEST.json` (relative
path, bytes and SHA-256 per file) and `nd36_retry_check.py`.

1. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\COPY_MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\nd36_retry_check.py" SHA256
```

Expected, in that order: TO_FILL_COPY_MANIFEST_SHA256 (COPY_MANIFEST.json);
e751720cb1f934a030b106a52e5b72f1955a4f88eaa06d2454eb304e46102258 (nd36_retry_check.py).

2. Check your TIP tree: the first must print exactly 814ce7f8dbe481c82f91e936f03611106054df30, the second nothing at
all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt status --porcelain --untracked-files=all
```

3. Read the d01 pass into answers (a). It prints one line `{"rows": N}`; record its exit code and N. A non-zero exit:
record the exit code and only the exception class name of its last line (the word before the first colon), never the
message, do not run it again, go to step 4.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt\benchmark\baselines\neg_advisor.py answers --prompts <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36\ND36_d01_prompts.json --run <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\ndev36 --out <USER_HOME>\local\shimmer-roles\S\NEG_DEV36\d01_check\ND36_d01_answers.json
```

4. The retry check (b) and (c), from the delivered copy. It prints one counts line (`retry rows R, retry records C,
lost L, empty E, answers whose extra_calls differ from their retry rows D`) and then one line starting `PASS:` or
`REFUSED:` (or `pass unreadable (<class>)`). Record its exit code and the five numbers and the result line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\nd36_retry_check.py --pass <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\ndev36
```

5. Check the tree again: the two commands of step 2 (the same expected output).

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36\ND36_D01_CHECK.json` with the Write tool (do not
overwrite; it must not exist yet) holding exactly: `result` ("done" or "stop"), `stopped_at_step` (null or the step
number), `digests_equal` (the two step 1 hashes in order, true or false each), `tree_head_equals`, `tree_clean`,
`answers_exit_code`, `answers_rows` (N, or null), `answers_error_class` (null, or the class name of step 3),
`retry_check_exit_code`, `retry_rows`, `retry_records`, `lost`, `empty`, `extra_calls_differ`,
`retry_check_result` (the `PASS: ...` or `REFUSED: ...` line as printed), `position_retries_non_empty` (true when
retry records is above 0), `after_head_equals`, `after_clean`. Nothing else: no card, item id, prompt, label, key,
reply, answer or text, no coverage, stance, label or measure.

7. Hash the hand-back once:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36\ND36_D01_CHECK.json" SHA256
```

then write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36\ND36_D01_CHECK_DONE.json` with the Write tool (do
not overwrite): `{"status": "DONE", "handback": "ND36_D01_CHECK.json", "handback_sha256": "<the hash just printed,
lower case>"}`.

STOP. Report only one line: `ND36_D01_CHECK DONE: answers exit X rows N, retry check exit Y (PASS or REFUSED), retry
records C`, or the step you stopped at.

## Notes for the lead

- Role S's TIP tree is S\trees\ND36\wt (cloned by ND36_BUILD; exists, 3 Dec) and its prompts file is the build's
  default output _xfer\S_to_lead\ND36\ND36_d01_prompts.json (exists). Existence checks only.
- KMP_DUPLICATE_LIB_OK: no command here carries a prefix; the start file sets it (as start_s_nd36_build.cmd did),
  and role S's commands inherit it.
- neg_advisor.answers writes its --out outside the repository and makes the parent folder; S\NEG_DEV36\d01_check
  is new (the start file refuses it when present).
- (c) P7 is read from the retry check's `retry records` count (records in ndev36\position_retries\audit\model_replies);
  `lost`, `empty` and the extra-calls line make it a proof, not a file count.
- The pass folder is copied unopened by place_nd36_d01_check.py: names, sizes and SHA-256 only; the lead never opens
  a reply record.
- Before starting: role_start_check on start_s_nd36_d01_check.cmd (it matches certutil, git -C rev-parse and status,
  and the two py commands against role_settings_S.json). Answer_by is written + 45 minutes.
- Start file text (role S, Sonnet, effort low; write CRLF, ASCII, exclusive create, into
  docs\loop\private\role_starts\start_s_nd36_d01_check.cmd):

```
@echo off
rem Role S session ND36_D01_CHECK (lead 3 Dec 2026, unpaid; dev36 re-run d01 check (ii), launch steps section 7, ND36_RUN_SEQUENCE steps 4 and 6; prereg section 8, P7; D-1249, D-1255): role S checks its TIP tree S\trees\ND36\wt at 814ce7f8, reads the copied d01 pass into answers with neg_advisor.py answers and its own ND36_d01_prompts.json, runs the delivered nd36_retry_check.py (e751720c) on the pass, and hands back exit codes and counts only in _xfer\S_to_lead\ND36. No API call, no key, no model. Sonnet, effort low, same flags as start_s_negatt4_score_a_r2.cmd. Placed by place_nd36_d01_check.py.
set CLAUDE_CODE_EFFORT_LEVEL=low
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
cd /d <USER_HOME>\local\shimmer-roles\S
if not exist ..\_xfer\lead_to_S\ND36_D01_CHECK\REQUEST_ROLE_S_ND36_D01_CHECK.md (echo REQUEST_ROLE_S_ND36_D01_CHECK.md missing: stop & exit /b 2)
findstr /c:"TO_FILL" ..\_xfer\lead_to_S\ND36_D01_CHECK\REQUEST_ROLE_S_ND36_D01_CHECK.md >nul && (echo the request still holds TO_FILL: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\ND36_D01_CHECK\COPY_MANIFEST.json (echo ND36_D01_CHECK COPY_MANIFEST.json missing: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\ND36_D01_CHECK\nd36_retry_check.py (echo ND36_D01_CHECK nd36_retry_check.py missing: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\ND36_D01_CHECK\ndev36\replay_measurement.json (echo ND36_D01_CHECK ndev36 missing: stop & exit /b 2)
if not exist trees\ND36\wt (echo trees\ND36\wt missing: stop & exit /b 2)
if not exist ..\_xfer\S_to_lead\ND36\ND36_d01_prompts.json (echo ND36_d01_prompts.json missing: stop & exit /b 2)
if exist NEG_DEV36\d01_check (echo S\NEG_DEV36\d01_check exists already: stop & exit /b 2)
if exist ..\_xfer\S_to_lead\ND36\ND36_D01_CHECK.json (echo ND36_D01_CHECK.json exists already: stop & exit /b 2)
if exist ..\_xfer\S_to_lead\ND36\ND36_D01_CHECK_DONE.json (echo ND36_D01_CHECK_DONE.json exists already: stop & exit /b 2)
echo start %DATE% %TIME% > "%~dp0s_nd36_d01_check_exit.txt"
claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_D01_CHECK\REQUEST_ROLE_S_ND36_D01_CHECK.md completely, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead" --append-system-prompt-file ROLE_S.md --settings role_settings_S.json --permission-mode acceptEdits --model sonnet --effort low --output-format json > "%~dp0session_result_S_ND36_D01_CHECK.json" 2> "%~dp0session_err_S_ND36_D01_CHECK.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0s_nd36_d01_check_exit.txt"
```
