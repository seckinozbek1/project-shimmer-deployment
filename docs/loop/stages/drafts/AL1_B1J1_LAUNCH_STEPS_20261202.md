# AL1 route A: B1-only J1 pass, launch steps (D-1222)

Written 2026-12-02 18:40 +0300 by a lead helper. Draft: nothing launched, placed or spent. Decisions: D-1217 (AL1
reopened, unpaid diagnosis first, money after attempt 4 and ContraDoc), D-1222 (route A, its five points). Script:
`tools/al1_b1j1_launch_plan.py` (55d4c485, commit 932f74b2), fixture checks `tools/al1_b1j1_launch_plan_checks.py`
(69e2555b; 5 checks, a block deal and 3 guards neutralised fail, "all 5 checks ran clean"). The prompts come from role
B (REQUEST_ROLE_B_AL1_B1J1_BUILD.md, builder `tools/al1_b1j1_build.py` 20d32b3f, commit f9e23d63).

## 1. What runs

| | Value |
|---|---|
| Arm | B1 alone, `--arms B1 --component "AL1 route A B1-only J1 pass (D-1222)"` (light_run's one-arm component mode; the system is quote_checked, so a one-arm run names its reason) |
| Commit | e9cccd287d64a628b7b1bc546bc901fdcb00941c (the pre-registration's B1 commit; config/cell_selection.json 51d3dc5b in the code package, checked by `dry`) |
| Items | the 47 staged tables al1_001 to al1_047 of role B's hand-back `_xfer\B_to_lead_dev\AL1_B1J1\al1_staged_b1j1` (workloads and items.json byte-equal to al1_staged_r2, ead4362d; only b1\replay_prompts.json new: J1, config 477fa07a, judge_direct and judge_reason on unsloth/phi-4-bnb-4bit, form b1 only, 432 prompts, b1 prompt ab607fd5) |
| Passes | `external/s05/NEW_SEMTAB_BIG/passes_b1.json` 3ba37325 (`[{"name": "groups", "replay": true, "args": ["--paths", "sdpa"]}]`: every group of the prompts file replayed, so both phi-4 groups) |
| Pin, lock | `external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json` 56eedc87, `external/s05/LIGHT_RUN/install.lock` 2e585327 (AL1's) |
| Machines | 2 A10 (`--types gpu_1x_a10`), one wave (at most 3 a wave): m1 the 24 odd tables al1_001, 003, ..., 047; m2 the 23 even tables al1_002, ..., 046 (dealt in turn in id order) |
| Purposes | al1-b1j1-m1, al1-b1j1-m2 |
| Out | `external/s05/AL1_20261202/b1j1/m1`, `.../m2`; logs `output\light_runs\AL1_B1J1_logs` |

## 2. Timing and money (220 s a table measured, 990 s overhead a machine; A10 at 1.29 USD an hour)

Hold = expected minutes rounded up to the next 5, plus 10 (the pre-registration's formula); run = hold - 10; item 15
(late wait 2 x 15 + 5 = 35). Guard forecast = hold/60 x 1.29 x 1.3; cap = 1.5 x forecast = hold x 0.041925 (written
0.0419).

| Machine | Tables | Expected | Hold | Run | Item | Forecast | Cap | Controller bound (12 + run + 35 + 4 min) | Hard bound (cap less 10 min) | Expected cost | Guard deadline / longest follow |
|---|---|---|---|---|---|---|---|---|---|---|---|
| m1 | 24 | 104.5 min | 115 | 105 | 15 | 3.2143 | 4.8214 (115 x 0.0419 = 4.82) | 156 min, 3.35 | 4.61 | 2.25 | 214.3 / 153 min |
| m2 | 23 | 100.8 min | 115 | 105 | 15 | 3.2143 | 4.8214 (4.82) | 156 min, 3.35 | 4.61 | 2.17 | 214.3 / 153 min |
| Both | 47 | | | | | 6.43 | **9.64** | 6.71 | 9.21 | **4.41** | |

Overrun the guard counts: 0.1505 a running machine, so 0.30 for the two. Both launches are under the 50 USD step
pre-approval (D-1127).

### D-1222 condition 1, as a check (`al1_b1j1_launch_plan.py money`, read only; exit 0 fits, 1 no fit, 3 wait)

1. Attempt 4 has run and ended: a launch_intent line whose purpose starts with `negatt4` exists in the reaper's
   ledgers and no `negatt4` machine is running (its actual spend is then in the guard's spend). Else: wait (exit 3).
2. ContraDoc's cap is reserved: if `output\light_runs\CD_FRESH_logs\n_fixed.txt` exists, ContraDoc's machines are in
   the guard's reading (running at cap, or closed at their actual); if a `cd-fresh-m` launch_intent exists but N is
   not fixed, wait (exit 3); if ContraDoc has not launched, the machines its own rule (a) admits now (4, else 2, else
   0) are reserved at 3.7733 each with their overrun.
3. PLAN_750 rule (a): spend + running caps + reserved ContraDoc caps + 9.6428 + 0.1505 x (running machines +
   reserved + 2) + R (6.59, the unspent #333 and Phase B gate reserve; the lead passes `--reserve` with what is still
   unspent) + M 1.5 is at most the ceiling of config/loop_spend_limits.json (750). Exit 0: fits, launch. Exit 1: the
   line printed carries the amount (9.64 at caps, about 4.41 expected) and the gap over 750.

Thresholds on the guard's spend S (nothing else running, R 6.59, M 1.5):
- ContraDoc not launched and admitted at N 40 (S at most 726.22): AL1 fits on top only while S is at most **716.27**.
- ContraDoc not launched and admitted only at N 20: AL1 never fits on top of its two reserved caps (its N 20 band,
  726.22 to 734.06, lies above 724.12); wait for ContraDoc to end.
- ContraDoc fixed and running at N 20 (caps 7.55): S at most 724.12; at N 40 (caps 15.09): S at most 716.27.
- ContraDoc ended (or fixed at N 0): S at most **731.97**.
A "no fit" while ContraDoc is reserved or running is read again once ContraDoc's machines have ended (its caps then
become its actual). Only a "no fit" with ContraDoc ended (or N 0) is final: then nothing is spent, the B3 arms are
reported alone with "declared B1 arm never ran; Run not valid", no all-F B1 line and no QS figure, and Seckin gets one
line: "AL1 B1 pass needs 9.64 USD at caps (expected about 4.41); it is <gap> USD over the 750 limit after attempt 4
and ContraDoc." Live reading at 18:33:56 (read only): wait, an attempt 4 machine running (spend 684.48, 1 machine
running, caps 4.78).

## 3. Before the launch

1. Role B's hand-back `_xfer\B_to_lead_dev\AL1_B1J1\DONE.json` with status DONE; then
   `py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py staged --expect-digests <its staged_digests_sha256>` PASS
   ("235 files ...; 47 bundles; 216 items, 432 prompts; ...").
2. `py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py dry --machine 1` and `--machine 2` PASS (light_run's own steps:
   system decision B1 component, pin, lock, code package with cell_selection 51d3dc5b, decoding check, items list with
   216 B1 rows over the two).
3. `money` exit 0, read just before; the lead writes the forecast line (below) into DECISIONS with the reading.
4. Fill `TO_FILL` in the start file below with the staged_digests SHA-256 of step 1, write it CRLF to
   `docs/loop/private/role_starts/start_al1_b1j1_launch.cmd` (lead-side: no role_start_check, which is for role
   sessions), and start it. The start file runs steps 1 to 3 again and launches only on a clean pass.

Forecast line (the lead fills the brackets):
"Forecast (AL1 route A, D-1222): B1-only J1 pass at e9cccd28 on the 47 tables, staged al1_staged_b1j1 staged_digests
[sha], 2 A10 (24, 23 tables), hold 115, run 105, item 15: guard forecast 6.43, caps 9.64, controller bound 6.71, hard
bound 9.21, expected 4.41; money check [time]: spend [s], running [n] (caps [c]), ContraDoc [basis], rule (a) [x]
against 750: fits; attempt 4 ended [time]; light_run.py blob [sha] at [lead tip]; start file [sha]; T0 = m1's
launch_intent (output\light_runs\AL1_B1J1_logs\t0.json); read time T0 + 160 minutes; later line (rule 13), never
replaces the read-time line."

## 4. Start file text (`start_al1_b1j1_launch.cmd`, lead-side, CRLF)

```
@echo off
rem AL1 route A (D-1222): the B1-only J1 pass on the 47 AL1 tables, two A10 at e9cccd28 (24 and 23 tables, hold 115, run 105, item 15; caps 4.8214 each, 9.64 in all; expected about 4.41). The arguments are built by tools/al1_b1j1_launch_plan.py, the same list for dry and launch.
rem Order: role B's hand-back checked, the two dry plans, the money condition (exit 0 fits, 1 no fit, 3 wait), then both launches in one wave; T0 is m1's launch_intent and the read time T0 + 160 minutes (written by cd_fresh_launch_gate.py intent, which reads any purpose).
rem Prepared, not run: start only after the forecast line is written in DECISIONS. No retry of a table or a machine before the read time.
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set LOGS=output\light_runs\AL1_B1J1_logs
set PLAN=py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py
set GATE=py -3.12 -X utf8 tools/loop/cd_fresh_launch_gate.py
if not exist %LOGS% mkdir %LOGS%
if exist %LOGS%\started.txt (echo AL1 B1J1 was started already: stop & exit /b 2)
if exist external\s05\AL1_20261202\b1j1 (echo the B1J1 output folder exists already: stop & exit /b 2)
echo dry %DATE% %TIME% > %LOGS%\dry.log
%PLAN% staged --expect-digests TO_FILL >> %LOGS%\dry.log 2>&1
if errorlevel 1 goto dryfail
%PLAN% dry --machine 1 >> %LOGS%\dry.log 2>&1
if errorlevel 1 goto dryfail
%PLAN% dry --machine 2 >> %LOGS%\dry.log 2>&1
if errorlevel 1 goto dryfail
%PLAN% money > %LOGS%\money.txt 2>&1
if errorlevel 3 goto wait
if errorlevel 1 goto nofit
type %LOGS%\dry.log
type %LOGS%\money.txt
%GATE% mark --out %LOGS%\mark.json > %LOGS%\started.txt
start "al1-b1j1-m1" /b %PLAN% launch --machine 1 --logs %LOGS%
%GATE% intent --purpose al1-b1j1-m1 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m1 --wait 240 --write-t0 %LOGS%\t0.json >> %LOGS%\started.txt
if errorlevel 1 (echo m1 has no launch_intent: m2 is not launched & exit /b 4)
start "al1-b1j1-m2" /b %PLAN% launch --machine 2 --logs %LOGS%
%GATE% intent --purpose al1-b1j1-m2 --mark %LOGS%\mark.json --exit-file %LOGS%\exit.txt --tag m2 --wait 240 >> %LOGS%\started.txt
type %LOGS%\started.txt
exit /b 0
:dryfail
type %LOGS%\dry.log
echo the staged check or a dry plan failed: stop, nothing launched
exit /b 2
:wait
type %LOGS%\money.txt
echo money: wait (attempt 4 not ended, or ContraDoc launching): nothing launched
exit /b 3
:nofit
type %LOGS%\money.txt
echo money: no fit under 750: nothing launched, nothing spent
exit /b 1
```

Checked 2 Dec 18:40: the block written CRLF is 45 lines, 45 CRLF, no lone LF, every line its own command (SHA-256
fcf167da2d2080bad9c6c9d79801defceec97137fbe05f0208f5a54c9b528a2e with TO_FILL unfilled); a copy run by cmd in the
scratchpad with PLAN and GATE replaced by argument printers took every line in order (staged, dry 1, dry 2, money,
mark, launch 1, intent m1, launch 2, intent m2; exit 0) and passed each argument list whole.

`launch` runs the dry plan again and then `tools/loop/light_run.py run` with the declared list (the component reason
holds spaces and parentheses, so it never passes through cmd quoting), its output to `LOGS\mN.log` and one line
`mN exit <code> <time>` to `LOGS\exit.txt`. `money.txt` is rewritten at each start, so a wait or a no fit can be
started again later (started.txt is written only at the launch).

## 5. During and after

- Follow: `LOGS\m1.log`, `LOGS\m2.log`; `tools/ordinary_final_live.py` as for other light runs. No retry of a table
  or a machine before the read time (T0 + 160). A table with no result at the read time counts F in the later B1
  line; a failed machine is not relaunched in this route.
- Fetch fallback (light_run's "transport step passed its deadline" usually leaves the job running on the machine):
  read the machine's name from its log or the ledger, then
  `py -3.12 -X utf8 tools/loop/light_run.py fetch --name <instance name> --out <the run folder light_run wrote under external/s05/AL1_20261202/b1j1/mN> --wait-minutes 30`
  (only before the read time; the watchdog still ends the machine at its deadline).
- At both exit lines, or at the read time, whichever comes first: copy of each run folder only
  `light_run_summary.json`, `plan.json` and `results\` to
  `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_score\inputs\runs_b1j1\<m1|m2>\<run id>\` (write-only),
  write `RUNS_B1J1_MANIFEST.json` beside them (names, sizes, SHA-256, as RUNS_MANIFEST.json), never opened; then
  place REQUEST_ROLE_B_AL1_SCORE_R4.md with its TO_FILL lines filled.
- Result line for DECISIONS: per machine remote_exit, tables at exit 0 with integrity passed (of 24 and 23), billed
  minutes and USD from the ledger, termination confirmed; label "later line (rule 13)".
