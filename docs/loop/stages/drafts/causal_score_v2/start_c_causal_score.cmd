@echo off
rem Role C session CAUSAL_SCORE (DRAFT by a lead helper, 3 Dec 2026, unpaid): role C checks the pinned runner run_causal_score.py by certutil and runs it once (G-20261203-1301); the runner scores B1, E (retry cs2) and QS and writes _handoff\CCAUSAL_SCORE.json itself (counts, digests, exit codes). No API call, no key, no model, no web. Placed by the lead (copy to role_starts as start_c_causal_score.cmd, ALLOWED_STARTS.json entry, role_start_check PASS, role_starter.py).
set CLAUDE_CODE_EFFORT_LEVEL=low
set CLAUDECODE=
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\C
if not exist ..\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md (echo REQUEST_ROLE_C_CAUSAL_SCORE.md missing: stop & exit /b 2)
findstr /c:"TO_FILL" ..\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md >nul && (echo the request still holds TO_FILL: stop & exit /b 2)
findstr /c:"ANSWER_BY" ..\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md >nul && (echo the request still holds ANSWER_BY: stop & exit /b 2)
findstr /c:"WRITTEN" ..\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md >nul && (echo the request still holds WRITTEN: stop & exit /b 2)
findstr /c:"RUNNER_SHA256" ..\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md >nul && (echo the request still holds RUNNER_SHA256: stop & exit /b 2)
if not exist ..\_xfer\lead_to_C\causal_score\run_causal_score.py (echo run_causal_score.py missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\m1\light-20261203T014002-7eef5b61 (echo B1 m1 run copy missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\m2\light-20261203T014032-7eef5b61 (echo B1 m2 run copy missing: stop & exit /b 2)
if not exist role_settings_C_score.json (echo role_settings_C_score.json missing: stop & exit /b 2)
if exist causal_score (echo C\causal_score exists already: stop & exit /b 2)
if exist ..\_handoff\CCAUSAL_SCORE.json (echo CCAUSAL_SCORE.json exists already: stop & exit /b 2)
if exist ..\_handoff\CCAUSAL_SCORE_STOPPED.json (echo CCAUSAL_SCORE_STOPPED.json exists already: stop & exit /b 2)
echo start %DATE% %TIME% > "%~dp0c_causal_score_exit.txt"
claude -p "Read ROLE_C.md in this folder and carry it out. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_C\causal_score\REQUEST_ROLE_C_CAUSAL_SCORE.md completely, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\R_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --append-system-prompt-file ROLE_C.md --settings role_settings_C_score.json --permission-mode acceptEdits --model sonnet --effort low --output-format json > "%~dp0session_result_C_CAUSAL_SCORE.json" 2> "%~dp0session_err_C_CAUSAL_SCORE.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0c_causal_score_exit.txt"
