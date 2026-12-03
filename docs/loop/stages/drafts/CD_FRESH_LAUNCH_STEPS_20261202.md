# ContraDoc near-copy run: launch steps for the two local arms and the cloud arm (2 December 2026)

Rewritten 2026-12-02 18:05 +0300 by a lead helper under D-1214 (CONTRADOC_FRESH_PREREG_20261202.md section 12).
The first text (17:12, commit aa007f78, blob SHA-256 9118ac4406e45ce2c4e68b3aa4bd9ff1b78adb89715be2987eb55fd785960d9f:
20 documents a machine, hold 150, run 135, start files A and B for one or two machines, sums at the 17:10 reading) is
superseded by D-1214 and kept in git history. Nothing launched, requested, sealed or spent for this text. The lead runs
these steps only after the prereg is FINAL (its DECISIONS line "CONTRADOC_FRESH_PREREG FINAL sha256 <hex>", the
forecast line, TO_FILL 8 answered) and after attempt 4's machines have ended (D-1210, D-1214 point 3).

## 1. What runs

- Runner: `tools/loop/light_run.py run` (not `run-set`: run-set chunks the whole set, starts chunks 8 s apart and sets
  its own hold), one call a machine with the argv run-set would build (light_run.py lines 963 to 968) and the values
  of prereg 12.2.
- Commit e9cccd287d64a628b7b1bc546bc901fdcb00941c (tag v1.0-beta-freeze-2), no variant. `--sealed-set
  external/s05/CD_FRESH_60`: light_run.sealed_set_items reads each item's B3 and B1 request from
  request/seal_request.json (26ed1764) and its seal_workloads.tar; no `--b1-passes` (light_run.py line 1107).
- Pin and lock: `external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json`, `external/s05/LIGHT_RUN/install.lock`.
- `--arms B3,B1 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 90 --item-minutes 20` (prereg 12.2).
- 10 documents a machine (light_run.split_ids over the sealed order; dry split at 18:04: (01 to 10), (11 to 20), (21
  to 30), (31 to 40), 10 each):
  - N 20: m1 cd_fresh_60_01 to _10, m2 _11 to _20;
  - N 40: m1 and m2 as above, m3 _21 to _30, m4 _31 to _40.
  Documents 41 to 60 are never run.
- Waves (rule 27): each machine 60 s or more after the previous one, at most 3 requested at once; the guard is read
  (rule (a) for the machines still to launch, and no running negatt4 machine) before each one by
  tools/loop/cd_fresh_launch_gate.py (fd068ceb, 7655ec04). T0 is m1's launch_intent ledger time (t0.json, read time
  T0 + 160 minutes beside it). A machine whose launch_intent is later than T0 + 5 minutes is dropped; N then falls
  to 20 when m1 and m2 were launched in time, else there is no run. m1 not launched (its process ended with no
  launch_intent): no run, and the start file renames started.txt and mark.json aside so a restart is allowed.
- Session `output/light_runs/CD_FRESH_session`, logs `output/light_runs/CD_FRESH_logs`, run folders at light_run's
  default `output/light_runs/<run_id>`. No machine or document is retried (section 3 of the prereg).

## 2. Pre-launch dry check (no launch, no spend)

```
set KMP_DUPLICATE_LIB_OK=TRUE
py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=['tools/loop','tools']; import light_run as lr; info=lr.sealed_set_info('external/s05/CD_FRESH_60'); o=info['order']; pin=json.load(open('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json',encoding='utf-8')); rows,p,rec=lr.sealed_set_items('external/s05/CD_FRESH_60',o[:40],['B3','B1'],'e9cccd287d64a628b7b1bc546bc901fdcb00941c',pin,sys.argv[1]); print(len(o),[(c[0],c[-1],len(c)) for c in lr.split_ids(o[:40],4)],len(rows),{k:v for k,v in rec.items()})" <EMPTY_SCRATCH_FOLDER>
py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py guard --machines 4 --cap 3.773
py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py guard --machines 2 --cap 3.773
```

The 17:11 run of the first command (two chunks) built 40 rows from seal_request
26ed176495d5518a4ec98627505e0faf0f205aa153c714e58f6b5a2363f22771; the split alone, run read-only at 18:04, gives the
four chunks above. The gate's read-only reading at 18:02: spend 684.01, 0 machines running, rule (a) 707.79 for four
machines and 699.95 for two, against 750.

## 3. Money (D-1193 rule: forecast = hold/60 x 1.29 x 1.3, cap = 1.5 x forecast; prereg 12.2 and 12.8)

Per machine: forecast 2.5155 USD, cap 3.7733; controller bound 12 + 90 + 45 + 4 = 151 minutes = 3.25 USD; hard bound
(cap less the 10-minute reserve) 3.56; expected 78.8 billed minutes = 1.69 (the slowest NEWPOOLS chunk); guard
deadline 165.5 minutes after launch, light_run's longest follow 152.

| N | Machines | Guard forecast | Caps | Controller bound | Hard bound | Expected |
|---|---|---|---|---|---|---|
| 20 | 2 | 5.03 | 7.55 | 6.49 | 7.12 | 3.39 |
| 40 | 4 | 10.06 | 15.09 | 12.99 | 14.23 | 6.78 |

N (prereg 12.3), on the guard's reading after attempt 4's machines have ended, rule (c) void, R 6.59 and M 1.5 if
still unspent, storage 0.99:
- N 40: rule (a) guard spend at most 726.22 (750 - 15.09 - 4 x 0.1505 - 6.59 - 1.5); rule (b) closed spend at most
  727.93 (750 - 0.99 - 12.99 - 6.59 - 1.5), plus the bound of any other running machine;
- N 20: rule (a) at most 734.06; rule (b) at most 734.43;
- neither: no run, money released. Attempt 4 at its caps (52.57, D-1210) from 683.98 would give 736.55: no N fits at
  caps; the room is decided by attempt 4's actual spend (D-1210).
The lead writes the reading, the two sums and the N chosen into the forecast line, then places the start file of
that N only. Each launch is under the 50 USD step pre-approval (D-1127). Seal 0 USD (D-1206).

Forecast line for DECISIONS (the lead fills the bracketed values at launch):
"Forecast (ContraDoc near-copy run, CONTRADOC_FRESH_PREREG FINAL sha256 [hex] at [commit]): N [20|40] by 12.3 (guard
[time]: spend [s], running caps [c]; rule (a) [x], rule (b) [y], under 750; attempt 4's machines ended [time]); [2|4]
A10, 10 documents each, hold 90, run 90, item 20: guard forecast [5.03|10.06], caps [7.55|15.09], controller bound
[6.49|12.99], expected [3.39|6.78]; cloud judge_reason [20|40] calls, cap 3.0 (API ceiling), expected [0.36|0.73];
light_run.py blob SHA-256 [sha] at [lead tip]; start file [name] SHA-256 [sha]; T0 = m1's launch_intent
(output\light_runs\CD_FRESH_logs\t0.json); read time T0 + 160 minutes."

## 4. Cloud arm (API; started only after N is fixed)

After the start file has written `output\light_runs\CD_FRESH_logs\n_fixed.txt` ("N 20" or "N 40"; "N 0" means no
run and no cloud call), and with the FOR_SECKIN heading and its approval line "Onay: kural 4, D-n (time)" (D-1212,
never "Seckin: evet"), the lead runs, once, in the background, for `<S>` = `cd_fresh_60_first20` (N 20) or
`cd_fresh_60_first40` (N 40) and `<SETS>` = `<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/CDFRESH_CLOUD_SUBSET`:

```
py -3.12 -X utf8 benchmark/baselines/cloud_reference.py plan --gate-set <SETS>/cloud/<S>/set_ids.json --gate-set-name <S> --gate-held <SETS>/cloud/<S>/held --prompts <PROMPTS> --group judge_reason
py -3.12 -X utf8 benchmark/baselines/cloud_reference.py run --gate-set <SETS>/cloud/<S>/set_ids.json --gate-set-name <S> --gate-held <SETS>/cloud/<S>/held --prompts <PROMPTS> --group judge_reason --cap-usd 3.0 --credit-usd <credit left, read then> --price-input-per-mtok 5.0 --price-output-per-mtok 25.0 --price-source "https://platform.claude.com/docs/en/about-claude/pricing, 2026-11-09" --deprecation-checked "https://platform.claude.com/docs/en/about-claude/model-deprecations, <date read>, not deprecated" --seckin-approved "<heading text without ##>" --out output/cloud_reference/cd_fresh_<N>_judge_reason
```

`<PROMPTS>` is role B's `<SETS>/cloud/<S>/b1_prompts.json` (first20 9075d316, first40 e00538bb) or, if the lead
tip's cloud_reference.py refuses it, the lead-tip rebuild from role B's `held\` whose prompts hash equals
TOKEN_COUNTS_CDFRESH_SUBSET.json's `prompt_digest_cloud` (as D-1182 did for SEM-TAB). The plan runs first with no call;
the run only on the N written in n_fixed.txt. judge_reason only, cap 3.0 USD (the API ceiling, not the 750 Lambda
limit), expected about 0.36 (N 20) or 0.73 (N 40) at fresh60's 0.0181 a call, 0.73 or 1.45 if the path makes 2 calls
a document. Its replies are read at the same read time; role B reads them with
external/s05/CD_FRESH_60/score/cloud_rows_capture.py (6d572295) and reading np_cd_first20 or np_cd_first40.

## 5. Start file N 20 (`docs/loop/private/role_starts/start_cd_fresh_n20.cmd`)

```
@echo off
rem ContraDoc near-copy run, N 20 (CONTRADOC_FRESH_PREREG_20261202 sections 9.1 and 12; D-1195, D-1206, D-1214).
rem Two A10, 10 documents each, 60 s or more apart: m1 cd_fresh_60_01 to _10, m2 _11 to _20, sealed set external/s05/CD_FRESH_60, B3 and B1 at e9cccd28.
rem Per machine hold 90, run 90, item 20, cap 3.773. Both: forecast 5.03 USD, caps 7.55, controller bound 6.49, expected 3.39.
rem Read time T0 + 160 minutes, T0 m1's launch_intent line (t0.json). No retry. Prepared, not run.
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set LOGS=output\light_runs\CD_FRESH_logs
set GATE=py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py
set CAP=3.773
set COMMON=--commit e9cccd287d64a628b7b1bc546bc901fdcb00941c --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json --install-lock external/s05/LIGHT_RUN/install.lock --sealed-set external/s05/CD_FRESH_60 --session output/light_runs/CD_FRESH_session --arms B3,B1 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 90 --item-minutes 20
set M1=--items cd_fresh_60_01,cd_fresh_60_02,cd_fresh_60_03,cd_fresh_60_04,cd_fresh_60_05,cd_fresh_60_06,cd_fresh_60_07,cd_fresh_60_08,cd_fresh_60_09,cd_fresh_60_10 --purpose cd-fresh-m1
set M2=--items cd_fresh_60_11,cd_fresh_60_12,cd_fresh_60_13,cd_fresh_60_14,cd_fresh_60_15,cd_fresh_60_16,cd_fresh_60_17,cd_fresh_60_18,cd_fresh_60_19,cd_fresh_60_20 --purpose cd-fresh-m2
if not exist %LOGS% mkdir %LOGS%
if exist %LOGS%\started.txt (echo the ContraDoc near-copy run was started already: stop & exit /b 2)
findstr /b /c:"Status: DRAFT" docs\loop\stages\CONTRADOC_FRESH_PREREG_20261202.md >nul
if not errorlevel 1 (echo the prereg still says Status: DRAFT: stop, nothing launched & exit /b 2)
powershell -NoProfile -Command "$h = (Get-FileHash docs\loop\stages\CONTRADOC_FRESH_PREREG_20261202.md -Algorithm SHA256).Hash.ToLower(); if (-not (Select-String -Path docs\loop\DECISIONS.md -SimpleMatch -Quiet -Pattern ('CONTRADOC_FRESH_PREREG FINAL sha256 ' + $h))) { exit 1 }"
if errorlevel 1 (echo DECISIONS holds no FINAL line with the prereg's SHA-256: stop, nothing launched & exit /b 2)
powershell -NoProfile -Command "if ((Get-FileHash external\s05\CD_FRESH_60\request\seal_request.json -Algorithm SHA256).Hash.ToLower() -ne '26ed176495d5518a4ec98627505e0faf0f205aa153c714e58f6b5a2363f22771') { exit 1 }"
if errorlevel 1 (echo seal_request.json is not 26ed1764: stop, nothing launched & exit /b 2)
%GATE% guard --machines 2 --cap %CAP% > %LOGS%\guard_before_m1.txt
if errorlevel 1 (type %LOGS%\guard_before_m1.txt & echo rule a fails for 2 machines or attempt 4 still runs: nothing launched & exit /b 2)
%GATE% mark --out %LOGS%\mark.json
if errorlevel 1 (echo mark.json exists: stop, nothing launched & exit /b 2)
type %LOGS%\guard_before_m1.txt > %LOGS%\started.txt
echo N 20 planned; prereg FINAL line and seal request checked >> %LOGS%\started.txt
start "cd-fresh-m1" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M1% > %LOGS%\m1.log 2>&1 & echo m1 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m1 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m1 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m1 --wait 240 --write-t0 %LOGS%\t0.json >> %LOGS%\started.txt
set E=%ERRORLEVEL%
if "%E%"=="3" goto m1_not_launched
if not "%E%"=="0" goto m1_unseen
ping -n 61 127.0.0.1 >nul
%GATE% guard --machines 1 --cap %CAP% >> %LOGS%\started.txt
if errorlevel 1 goto below_20
start "cd-fresh-m2" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M2% > %LOGS%\m2.log 2>&1 & echo m2 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m2 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m2 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m2 --wait 240 --t0 %LOGS%\t0.json --within 5 >> %LOGS%\started.txt
if errorlevel 1 goto below_20
echo N fixed: 20, reading np_cd_first20, set cd_fresh_60_first20 >> %LOGS%\started.txt
(echo N 20)> %LOGS%\n_fixed.txt
echo ContraDoc near-copy run N 20 started; logs, T0 and read time in %LOGS%
exit /b 0
:below_20
echo below N 20: no run, no cloud call; any machine already started runs to its own end and is not read; the lead decides whether to end it >> %LOGS%\started.txt
(echo N 0)> %LOGS%\n_fixed.txt
exit /b 5
:m1_not_launched
echo m1 was not launched: no run; restart allowed >> %LOGS%\started.txt
ren %LOGS%\started.txt started_m1_not_launched_%RANDOM%.txt
ren %LOGS%\mark.json mark_m1_not_launched_%RANDOM%.json
exit /b 3
:m1_unseen
echo m1's launch_intent was not seen in 240 s and its process has not ended: no further machine; the lead reads the ledger and m1.log >> %LOGS%\started.txt
exit /b 4
```

## 6. Start file N 40 (`docs/loop/private/role_starts/start_cd_fresh_n40.cmd`)

```
@echo off
rem ContraDoc near-copy run, N 40 (CONTRADOC_FRESH_PREREG_20261202 sections 9.1 and 12; D-1195, D-1206, D-1214).
rem Four A10, 10 documents each, 60 s or more apart, at most 3 at once: m1 cd_fresh_60_01 to _10, m2 _11 to _20, m3 _21 to _30, m4 _31 to _40, sealed set external/s05/CD_FRESH_60, B3 and B1 at e9cccd28.
rem Per machine hold 90, run 90, item 20, cap 3.773. All four: forecast 10.06 USD, caps 15.09, controller bound 12.99, expected 6.78.
rem Read time T0 + 160 minutes, T0 m1's launch_intent line (t0.json). A machine refused, not launched or later than T0 + 5 stops the rest: N falls to 20 when m1 and m2 are in, else no run. No retry. Prepared, not run.
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set LOGS=output\light_runs\CD_FRESH_logs
set GATE=py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py
set CAP=3.773
set COMMON=--commit e9cccd287d64a628b7b1bc546bc901fdcb00941c --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json --install-lock external/s05/LIGHT_RUN/install.lock --sealed-set external/s05/CD_FRESH_60 --session output/light_runs/CD_FRESH_session --arms B3,B1 --types gpu_1x_a10 --hold-minutes 90 --run-minutes 90 --item-minutes 20
set M1=--items cd_fresh_60_01,cd_fresh_60_02,cd_fresh_60_03,cd_fresh_60_04,cd_fresh_60_05,cd_fresh_60_06,cd_fresh_60_07,cd_fresh_60_08,cd_fresh_60_09,cd_fresh_60_10 --purpose cd-fresh-m1
set M2=--items cd_fresh_60_11,cd_fresh_60_12,cd_fresh_60_13,cd_fresh_60_14,cd_fresh_60_15,cd_fresh_60_16,cd_fresh_60_17,cd_fresh_60_18,cd_fresh_60_19,cd_fresh_60_20 --purpose cd-fresh-m2
set M3=--items cd_fresh_60_21,cd_fresh_60_22,cd_fresh_60_23,cd_fresh_60_24,cd_fresh_60_25,cd_fresh_60_26,cd_fresh_60_27,cd_fresh_60_28,cd_fresh_60_29,cd_fresh_60_30 --purpose cd-fresh-m3
set M4=--items cd_fresh_60_31,cd_fresh_60_32,cd_fresh_60_33,cd_fresh_60_34,cd_fresh_60_35,cd_fresh_60_36,cd_fresh_60_37,cd_fresh_60_38,cd_fresh_60_39,cd_fresh_60_40 --purpose cd-fresh-m4
if not exist %LOGS% mkdir %LOGS%
if exist %LOGS%\started.txt (echo the ContraDoc near-copy run was started already: stop & exit /b 2)
findstr /b /c:"Status: DRAFT" docs\loop\stages\CONTRADOC_FRESH_PREREG_20261202.md >nul
if not errorlevel 1 (echo the prereg still says Status: DRAFT: stop, nothing launched & exit /b 2)
powershell -NoProfile -Command "$h = (Get-FileHash docs\loop\stages\CONTRADOC_FRESH_PREREG_20261202.md -Algorithm SHA256).Hash.ToLower(); if (-not (Select-String -Path docs\loop\DECISIONS.md -SimpleMatch -Quiet -Pattern ('CONTRADOC_FRESH_PREREG FINAL sha256 ' + $h))) { exit 1 }"
if errorlevel 1 (echo DECISIONS holds no FINAL line with the prereg's SHA-256: stop, nothing launched & exit /b 2)
powershell -NoProfile -Command "if ((Get-FileHash external\s05\CD_FRESH_60\request\seal_request.json -Algorithm SHA256).Hash.ToLower() -ne '26ed176495d5518a4ec98627505e0faf0f205aa153c714e58f6b5a2363f22771') { exit 1 }"
if errorlevel 1 (echo seal_request.json is not 26ed1764: stop, nothing launched & exit /b 2)
%GATE% guard --machines 4 --cap %CAP% > %LOGS%\guard_before_m1.txt
if errorlevel 1 (type %LOGS%\guard_before_m1.txt & echo rule a fails for 4 machines or attempt 4 still runs: nothing launched; the lead reads N again & exit /b 2)
%GATE% mark --out %LOGS%\mark.json
if errorlevel 1 (echo mark.json exists: stop, nothing launched & exit /b 2)
type %LOGS%\guard_before_m1.txt > %LOGS%\started.txt
echo N 40 planned; prereg FINAL line and seal request checked >> %LOGS%\started.txt
start "cd-fresh-m1" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M1% > %LOGS%\m1.log 2>&1 & echo m1 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m1 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m1 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m1 --wait 240 --write-t0 %LOGS%\t0.json >> %LOGS%\started.txt
set E=%ERRORLEVEL%
if "%E%"=="3" goto m1_not_launched
if not "%E%"=="0" goto m1_unseen
ping -n 61 127.0.0.1 >nul
%GATE% guard --machines 3 --cap %CAP% >> %LOGS%\started.txt
if errorlevel 1 goto below_20
start "cd-fresh-m2" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M2% > %LOGS%\m2.log 2>&1 & echo m2 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m2 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m2 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m2 --wait 240 --t0 %LOGS%\t0.json --within 5 >> %LOGS%\started.txt
if errorlevel 1 goto below_20
ping -n 61 127.0.0.1 >nul
%GATE% guard --machines 2 --cap %CAP% >> %LOGS%\started.txt
if errorlevel 1 goto n20
start "cd-fresh-m3" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M3% > %LOGS%\m3.log 2>&1 & echo m3 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m3 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m3 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m3 --wait 240 --t0 %LOGS%\t0.json --within 5 >> %LOGS%\started.txt
if errorlevel 1 goto n20
ping -n 61 127.0.0.1 >nul
%GATE% guard --machines 1 --cap %CAP% >> %LOGS%\started.txt
if errorlevel 1 goto n20
start "cd-fresh-m4" /b cmd /v:on /c "py -3.12 -X utf8 -u tools/loop/light_run.py run %COMMON% %M4% > %LOGS%\m4.log 2>&1 & echo m4 exit !ERRORLEVEL! !DATE! !TIME! >> %LOGS%\exit.txt"
echo m4 started %DATE% %TIME% >> %LOGS%\started.txt
%GATE% intent --purpose cd-fresh-m4 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m4 --wait 240 --t0 %LOGS%\t0.json --within 5 >> %LOGS%\started.txt
if errorlevel 1 goto n20
echo N fixed: 40, reading np_cd_first40, set cd_fresh_60_first40 >> %LOGS%\started.txt
(echo N 40)> %LOGS%\n_fixed.txt
echo ContraDoc near-copy run N 40 started; logs, T0 and read time in %LOGS%
exit /b 0
:n20
echo N fixed: 20, reading np_cd_first20, set cd_fresh_60_first20; a later machine was refused by rule a, not launched or later than T0 + 5, and no further machine was started; a machine already started past m2 runs to its end and is not read >> %LOGS%\started.txt
(echo N 20)> %LOGS%\n_fixed.txt
exit /b 0
:below_20
echo below N 20: no run, no cloud call; any machine already started runs to its own end and is not read; the lead decides whether to end it >> %LOGS%\started.txt
(echo N 0)> %LOGS%\n_fixed.txt
exit /b 5
:m1_not_launched
echo m1 was not launched: no run; restart allowed >> %LOGS%\started.txt
ren %LOGS%\started.txt started_m1_not_launched_%RANDOM%.txt
ren %LOGS%\mark.json mark_m1_not_launched_%RANDOM%.json
exit /b 3
:m1_unseen
echo m1's launch_intent was not seen in 240 s and its process has not ended: no further machine; the lead reads the ledger and m1.log >> %LOGS%\started.txt
exit /b 4
```

## 7. Placing (lead)

Copy the chosen block, unchanged and with CRLF line ends, to its .cmd path; add it to
docs/loop/private/role_starts/ALLOWED_STARTS.json; start it through tools/loop/role_starter.py after role_start_check
PASS (LOOP-IO-A); write the .cmd's SHA-256 into the forecast line. Only one of the two is placed and started. After
the run: the session is copied as it stands at the read time to role B (prereg sections 6, 8 and 12), never re-run;
role B first runs `cd_fresh_paired.py faults` on the copied run summaries and session (prereg 12.2), then the three
readings with the launched N's reading and set file.

## 8. Open for the lead

- TO_FILL 8 of the prereg: role B's counts-only answers (REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md).
- The new cloud_rows_capture copy (external/s05/CD_FRESH_60/score/, not tracked by git) reaches role B by its hash
  6d572295 (and its checks e7fb9ade).
- light_run.py's blob SHA-256 at the lead tip of the launch goes into the forecast line.
- The start files have not been executed in any form (the gate's checks ran on fixtures, its guard mode once
  read-only); a dry run of the .cmd control flow with light_run replaced by a stub is not done.
