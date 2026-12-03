# Final gate for #333: launch kit (draft, nothing launched)

Built 3 December 2026 on branch worktree-agent-ae009b8251cac7075. Tested commit (FINAL_SHA): 935d6673a62369771a1ba5000c6caecbb8af5d3f
(child of lead tip 19420481; adds only VERSION 1.0.0b1, CITATION.cff, CHANGELOG.md). This kit file and the release drafts are docs-only
commits above it; the gate stands for FINAL_SHA, and a docs-only descendant keeps it standing (G1 rule). Tag target: FINAL_SHA.

## 0. Preconditions

1. The lead fast-forwards lead/night-20261119 to FINAL_SHA (no lead commit under scripts/, tools/, config/, benchmark/ since 19420481; any
   such commit voids this gate and the version commit must be rebased on it, then a new FINAL_SHA).
2. FINAL_SHA is under a refs/remotes/backup-private/ ref (suite_launch refuses otherwise):
   `py -3.12 -X utf8 tools/loop/backup_private.py --dry-run`, then `py -3.12 -X utf8 tools/loop/backup_private.py`, then
   `git merge-base --is-ancestor 935d6673a62369771a1ba5000c6caecbb8af5d3f refs/remotes/backup-private/lead/night-20261119` (if it did not
   move: `git fetch backup-private`, repeat).
3. Tools commit d05f8c982a3d1bff05e385d7e061f74fa876150d is on backup-private gate/tool (checked 3 Dec: present).
4. Machine slot: D-1232 allows 4 loop machines; dev36 holds 3, so the gate launches when the guard admits it (3 or fewer running), and not in
   the same minute as a dev36 wave (rule 27, 60 s apart). A guard refusal opens no instance.
5. The DECISIONS launch line is written first (section 5).

## 1. Prepare (unpaid, no network; run in the main checkout, which holds external/ and docs/loop/private)

The G1 prepare.py is not tracked. Make the final copy with a pinned sed script (changes only label, snapshot prefix, folder, manifest and
job names, minutes cap 95; KNOWN_REDS, pin 56eedc87, lock 2e585327, wheels from CAUSAL_LEAK_20261202 and GATE_SECONDS_CAP 4800 unchanged;
the sed script was tested on a copy and the result compiles; the docstring keeps the old label and does not matter):

```
mkdir "<USER_HOME>\local\shimmer-deployment\external\s05\GATE_FINAL333_20261203"
sed -f "<USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad\final333\prep_edit.sed" "<USER_HOME>\local\shimmer-deployment\external\s05\GATE_PHASEB_G1_20261202\prepare.py" > "<USER_HOME>\local\shimmer-deployment\external\s05\GATE_FINAL333_20261203\prepare.py"
py -3.12 -X utf8 "external/s05/GATE_FINAL333_20261203/prepare.py" --commit 935d6673a62369771a1ba5000c6caecbb8af5d3f --tools-commit d05f8c982a3d1bff05e385d7e061f74fa876150d
```

The sed script content (if the scratchpad is gone), one expression per line:

```
s/^LABEL = 'phaseb_g1'/LABEL = 'final333'/
s/^MINUTES_CAP = 105 .*/MINUTES_CAP = 95             # A10 1.29 USD\/h: worst case 2.04 USD, guard forecast 2.65 USD (D-1306 approved 2.0 USD)/
s/20261202_gate_/20261203_gate_/g
s/GATE_PHASEB_G1_20261202/GATE_FINAL333_20261203/g
s/name='gate-phaseb-g1'/name='gate-final333'/
s/job='gate-phaseb-g1-%s'/job='gate-final333-%s'/
```

It writes docs/loop/private/runner_snapshots/20261203_gate_final333 and external/s05/GATE_FINAL333_20261203/manifest.json, and prints the
manifest SHA-256 (TO_FILL: MANIFEST_SHA256, needed in the start file).

## 2. Proofs and dry run (no network, rents nothing)

```
py -3.12 -X utf8 tools/loop/suite_launch_checks.py proof_gate_kind
py -3.12 -X utf8 tools/loop/suite_launch_checks.py proof_gate_job
py -3.12 -X utf8 tools/loop/suite_launch_checks.py proof_gate_launch
py -3.12 -X utf8 tools/loop/suite_launch.py "external/s05/GATE_FINAL333_20261203/manifest.json"
```

The dry run must exit 0 and show: files 5 matching, commit an ancestor of a backup-private ref, 16 wheels, bundle verify ok, gpu_1x_a10
us-east-1, minutes cap 95, worst about 2.04 USD, guard forecast about 2.65 USD, within the 50 USD step. If it flags the provider inventory
as old, refresh the inventory first.

## 3. Start file (CRLF; docs/loop/private/role_starts/start_gate_final333.cmd; check with `py -3.12 -X utf8 tools/loop/role_start_check.py`)

Replace MANIFEST_SHA256 after section 1. Same shape as the G1 file (GATE_PHASEB_G1_LAUNCH_STEPS_20261202.md section 5).

```bat
@echo off
rem Rented final gate for #333 (D-1306): tools/loop/suite_launch.py, kind gate, one A10. No seal, no admit, nothing heavy on the laptop.
rem Tested commit 935d6673a62369771a1ba5000c6caecbb8af5d3f (version 1.0.0b1 on lead tip 19420481). Tools commit d05f8c982a3d1bff05e385d7e061f74fa876150d on backup-private gate/tool.
rem Manifest external/s05/GATE_FINAL333_20261203/manifest.json (SHA-256 TO_FILL: MANIFEST_SHA256).
rem D-1232: at most 4 loop machines; start only when the guard admits it. A guard refusal opens no instance; rename started.txt aside before a retry.
rem Money: minutes cap 95 at 1.29 USD an hour: worst 2.04 USD, guard forecast 2.65 USD; expected 1.4 to 1.5 USD (66 to 70 billed min).
rem Read: results job_report.json gate block: failing_matches_expected, failing_not_expected, expected_not_failing.
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
if not exist "output\light_runs\GATE_FINAL333_logs" mkdir "output\light_runs\GATE_FINAL333_logs"
if exist "output\light_runs\GATE_FINAL333_logs\started.txt" (echo final gate was started already: stop & exit /b 2)
findstr /c:"935d6673a62369771a1ba5000c6caecbb8af5d3f" "external\s05\GATE_FINAL333_20261203\manifest.json" >nul || (echo the manifest names another commit: stop & exit /b 2)
for %%P in (proof_gate_kind proof_gate_job proof_gate_launch) do (
  py -3.12 -X utf8 "tools/loop/suite_launch_checks.py" %%P >> "output\light_runs\GATE_FINAL333_logs\checks.log" 2>&1
  if errorlevel 1 (echo suite_launch_checks %%P failed: stop & exit /b 2)
)
py -3.12 -X utf8 "tools/loop/suite_launch.py" "external/s05/GATE_FINAL333_20261203/manifest.json" > "output\light_runs\GATE_FINAL333_logs\dry_run.log" 2>&1
if errorlevel 1 (echo dry run refused, see output\light_runs\GATE_FINAL333_logs\dry_run.log: stop & exit /b 2)
echo start %DATE% %TIME% > "output\light_runs\GATE_FINAL333_logs\started.txt"
py -3.12 -X utf8 -u "tools/loop/suite_launch.py" "external/s05/GATE_FINAL333_20261203/manifest.json" --execute > "output\light_runs\GATE_FINAL333_logs\launch.log" 2>&1
echo exit %ERRORLEVEL% %DATE% %TIME% >> "output\light_runs\GATE_FINAL333_logs\started.txt"
```

## 4. The exact launch command (the lead starts it from its own shell in the background; a "denetci:" line only if the command guard refuses)

```
py -3.12 -X utf8 -u tools/loop/suite_launch.py "external/s05/GATE_FINAL333_20261203/manifest.json" --execute
```

Or the start file above (it repeats the proofs and the dry run first, then this command).

## 5. DECISIONS launch line (write before launch, with the minute's spend and running-machine reading from the guard)

"Launch: final gate for #333 (suite_launch kind gate) on 935d6673, one A10 at 1.29 USD an hour; about 1.4 to 1.5 USD expected (minutes
cap 95: worst 2.04, guard forecast 2.65), within the 50 USD step pre-approval and Seckin's yes of 13:50 (D-1306); expected 65 to 75 billed
minutes." Money check from STEPS.md: 724.58 spent + dev36 cap 10 + live session reserve 7.6 + 2.04 = 744.22 under 750 (D-1314 added the
causal rerun caps 5.59; recheck the room at launch, the guard decides).

## 6. Expected result (read only the gate block of results/shimmer-loop-suite-gate-final333-*/results/job_report.json)

- total 636 (CHECKS has 636 entries in this tree: the 634 of 61c9cf82 plus 845 and 846); tested_commit equals 935d6673...
- failing equals exactly the 11 known reds 28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348: failing_matches_expected true,
  failing_not_expected empty, expected_not_failing empty, timed_out false.
- skips as G1: 1, 145, 292, 306, 310, 341 (a few more are not a failure; read each).
- Time: about 5 min boot and env, about 55 min gate (gate seconds near 3,260 for 636 checks; cap 4,800), 1 min return; 66 to 70 billed min.
- Cost: expected 1.42 to 1.51 USD; step_cost forecast 1.96; cap: minutes cap 95 (worst 2.04 USD, guard 2.65 USD).
- Result line: "final gate at 935d6673: the 11 known reds only, 636 checks, A10, X billed min, Y USD" (X, Y TO_FILL).
- Red cases: see STEPS.md section 4 (failing_not_expected: no tag, diagnose each, one fix and one re-gate under D-1088; expected_not_failing:
  record the new list; timed_out or no report: check ssh and the file system first, the job may still run).
- Tag after a green read only: `git tag -a v1.0-beta 935d6673a62369771a1ba5000c6caecbb8af5d3f -m "<result line>"` after confirming the tag
  is absent and the tree equals the tested commit (freeze_tag.py does not read job_report.json); then backup_private.py pushes it.
  No push to origin or public tag without the operator's push word.
