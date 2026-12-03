@echo off
rem #241 speed measurement on the demo path (DEMO_PLAN_20261202.md section 4, PLAN_750_20261202.md item 3).
rem One gpu_1x_a10, timings only, dev items; draft for the lead to place under docs\loop\private\role_starts\.
rem Four light_run calls through tools\demo241_launch_plan.py: 1 cold document (hold 52, cap 2.18, keep-warm),
rem 2 warm document, 3 warm negotiation round (only with NEGDEC set to a dated decision), 4 warm contradoc_val34_01
rem without keep-warm (light_run ends the machine), then end (any demo241 machine left) and the report.
setlocal
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set LOGS=output\light_runs\DEMO241_logs
rem NEGDEC: the D-n admitting call 3 (v2val_1 smoke chunk at 87541262); empty skips call 3.
set NEGDEC=
if not exist %LOGS% mkdir %LOGS%
if exist %LOGS%\c1.started (echo the measurement was started already: stop & exit /b 2)
py -3.12 -X utf8 tools\demo241_launch_plan_checks.py > %LOGS%\checks.log 2>&1
if errorlevel 1 (echo fixture checks failed: not launched >> %LOGS%\exit.txt & exit /b 2)
py -3.12 -X utf8 tools\demo241_launch_plan.py dry > %LOGS%\dry.log 2>&1
if errorlevel 1 (echo dry plan failed: not launched >> %LOGS%\exit.txt & exit /b 2)
py -3.12 -X utf8 tools\demo241_launch_plan.py launch --call 1 --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo c1 exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
py -3.12 -X utf8 tools\demo241_launch_plan.py launch --call 2 --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo c2 exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
if "%NEGDEC%"=="" goto skip3
py -3.12 -X utf8 tools\demo241_launch_plan.py launch --call 3 --decision %NEGDEC% --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo c3 exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
py -3.12 -X utf8 tools\demo241_launch_plan.py launch --call 4 --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo c4 exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
goto finish
:skip3
echo c3 skipped: no decision %DATE% %TIME% >> %LOGS%\exit.txt
py -3.12 -X utf8 tools\demo241_launch_plan.py launch --call 4 --after 2 --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo c4 exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
:finish
py -3.12 -X utf8 tools\demo241_launch_plan.py end --logs %LOGS% >> %LOGS%\sequence.log 2>&1
echo end exit %ERRORLEVEL% %DATE% %TIME% >> %LOGS%\exit.txt
py -3.12 -X utf8 tools\demo241_launch_plan.py report --logs %LOGS% --out %LOGS%\report.md > %LOGS%\report.log 2>&1
echo done %DATE% %TIME% >> %LOGS%\exit.txt
endlocal
