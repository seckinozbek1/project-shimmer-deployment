@echo off
rem Role C session CAUSAL_B1_REPLIES (DRAFT by a lead helper, 3 Dec 2026, unpaid; item O6 of CAUSAL_SHIMMER_PASS_STEPS_20261203.md, D-1247 addendum point 5): role C checks the delivered causal_b1_replies_digest.py (477e71db), recomputes the B1 replies list with it on its own copy under _xfer\R_to_C\causal_b1_local (m1 and m2 run folders), compares with the delivered list and manifest, and hands back counts and digests only in _handoff\CCAUSAL_B1_REPLIES.json. No API call, no key, no model, no web. Sonnet, effort low, flags as start_s_nd36_d01_check.cmd. Placed by the lead (copy to role_starts as start_c_causal_b1_replies.cmd, ALLOWED_STARTS.json entry, role_start_check PASS, role_starter.py).
set CLAUDE_CODE_EFFORT_LEVEL=low
set CLAUDECODE=
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\C
if not exist ..\_xfer\lead_to_C\causal_b1_replies\REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md (echo REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md missing: stop & exit /b 2)
findstr /c:"TO_FILL" ..\_xfer\lead_to_C\causal_b1_replies\REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md >nul && (echo the request still holds TO_FILL: stop & exit /b 2)
findstr /c:"ANSWER_BY" ..\_xfer\lead_to_C\causal_b1_replies\REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md >nul && (echo the request still holds ANSWER_BY: stop & exit /b 2)
findstr /c:"WRITTEN" ..\_xfer\lead_to_C\causal_b1_replies\REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md >nul && (echo the request still holds WRITTEN: stop & exit /b 2)
if not exist ..\_xfer\lead_to_C\causal_b1_replies\causal_b1_replies_digest.py (echo causal_b1_replies_digest.py missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\m1 (echo R_to_C causal_b1_local\m1 missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\m2 (echo R_to_C causal_b1_local\m2 missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\CAUSAL_B1_RUNS_MANIFEST.json (echo R_to_C CAUSAL_B1_RUNS_MANIFEST.json missing: stop & exit /b 2)
if not exist ..\_xfer\R_to_C\causal_b1_local\B1_REPLIES_DIGESTS.txt (echo R_to_C B1_REPLIES_DIGESTS.txt missing: stop & exit /b 2)
if exist causal_b1_replies (echo C\causal_b1_replies exists already: stop & exit /b 2)
if exist ..\_handoff\CCAUSAL_B1_REPLIES.json (echo CCAUSAL_B1_REPLIES.json exists already: stop & exit /b 2)
if exist ..\_handoff\CCAUSAL_B1_REPLIES_STOPPED.json (echo CCAUSAL_B1_REPLIES_STOPPED.json exists already: stop & exit /b 2)
echo start %DATE% %TIME% > "%~dp0c_causal_b1_replies_exit.txt"
claude -p "Read ROLE_C.md in this folder and carry it out. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_C\causal_b1_replies\REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md completely, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\R_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --append-system-prompt-file ROLE_C.md --settings role_settings_C.json --permission-mode acceptEdits --model sonnet --effort low --output-format json > "%~dp0session_result_C_CAUSAL_B1_REPLIES.json" 2> "%~dp0session_err_C_CAUSAL_B1_REPLIES.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0c_causal_b1_replies_exit.txt"
