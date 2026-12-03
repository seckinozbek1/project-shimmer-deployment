# Gate G1 for phase B: launch steps (draft, nothing launched)

Written 2 December 2026, 21:34 to 21:47 +0300, by a helper for the lead. Nothing was launched, sealed, pushed or committed.
Sources: PLAN_750_20261202.md item 10 and section 5 row L1; D-1177, D-1192, D-1196, D-1218, D-1232 and the 16:28
note (checks left for the rented gate); RULES_20261201.md rule 18; CLAUDE_REFERENCE CONTROLLER-BINDING, GATE-ARM-A,
ROUTE-S-A; tools/loop/suite_launch.py (gate kind, GATE_SHA256 1a83e331). Pattern copied from the two rented gates of
today: external/s05/GATE_NEGATT4_20261202 (prepare.py, manifest) and docs/loop/private/role_starts/start_gate_e9cccd28.cmd
and start_gate_negatt4.cmd, with the started.txt guard of start_causal_leak2.cmd.

## 1. Which commit G1 binds

- Bind **965ff065e490975e5973c8376e7cbbf4d9c8d5cc** (lead tip at 21:37, D-1232). It holds phase B (0e6d86ee),
  INFRA-059 (25bf3eb5), the gate fixes for 292, 395, 530 (dd4464ac) and 339 (cd05a567), and the D-1232 guard change.
- Why not an earlier commit: 965ff065 changes `tools/loop_budget_guard.py` (a bound controller file and a gated
  file, proved by check 465 through tools/loop/spend_limits_checks.py), `config/loop_spend_limits.json` and
  `tools/loop/spend_limits_checks.py`. A G1 on 51d338b5 (the newest lead commit on backup-private) would therefore
  not stand as the final gate (PLAN_750 item 10: "only if no gated file changes after it; otherwise G2").
- Record-only commits: the four commits 51d338b5..5f729654 changed only `docs/loop/DECISIONS.md` and two files under
  `docs/loop/stages/drafts/`. No check reads the real DECISIONS.md or OPEN_ITEMS.md (checks 296 and 315 read fixture
  copies; standing_orders_check reads it live, not inside the gate), and neither file is in any seal's
  `local_control_hashes` or runtime files. So a later commit that touches only DECISIONS.md, OPEN_ITEMS.md or
  drafts changes no gated or bound file, and G1 on 965ff065 still stands for it. Any later commit touching
  `scripts/`, `tools/`, `config/`, `benchmark/` or a check does not: then G1 binds that commit instead (re-run
  prepare.py into a fresh folder) or G2 follows.
- Not in the commit: `benchmark/baselines/quote_read.py` is modified in the main checkout and uncommitted (seen in
  git status at 21:37). quote_read.py is the quote rule of QUOTE-CHECKED-A; G1 tests the committed blob, not this
  edit. If that edit is meant to land, it lands before G1 and G1 binds the commit that carries it.

### backup-private

`suite_launch` refuses the gate kind unless the tested commit is in the history of some `refs/remotes/backup-private/`
ref. At 21:37: `git merge-base --is-ancestor HEAD refs/remotes/backup-private/lead/night-20261119` exit 1 (not
there; that ref's tip is 51d338b5, 20:50). 0e6d86ee, 25bf3eb5 and dd4464ac are there; the tools commit
d05f8c982a3d1bff05e385d7e061f74fa876150d is on `refs/remotes/backup-private/gate/tool`.
**A backup push is needed first**: `tools/loop/backup_private.py` (BACKUP-A) to put 965ff065 (or the later commit
G1 binds) on backup-private. Not done here.

## 2. The prepared files

| Path | SHA-256 |
|---|---|
| external/s05/GATE_PHASEB_G1_20261202/prepare.py | 15a0fa2612962d5cf27de44a1823d3f4e1809ed05f10be0a412c69f24df219e5 |
| external/s05/GATE_PHASEB_G1_20261202/manifest.json (commit 965ff065, name gate-phaseb-g1) | fc8738d1e3afe9124632109d8ad811956f105841d708de349d353356c13908ca |
| snapshot docs/loop/private/runner_snapshots/20261202_gate_phaseb_g1/gate_job.py (tools commit d05f8c98) | 12c0bb8f4377575ed42a7900c116f26032ba31f6a66d646fcd9781b158665a82 |
| .../light_remote.py (tools commit d05f8c98) | 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 |
| .../pin.json (light pin) | 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3 |
| .../install.lock | 2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38 |
| .../job_spec.json (job gate-phaseb-g1-965ff065, tested 965ff065, tools d05f8c98, expected failing the 11 known reds, gate cap 4,800 s) | 1500888c18401285de1df986b992fdc7a115f8eb291cf9ffefe0c8ae752589df |
| wheels: external/s05/GEN_API2_RENTED/wheels, the same 16 wheels and hashes as GATE_NEGATT4 and GATE_E9CCCD28 | (in the manifest) |
| bundle made by the dry run: external/s05/GATE_PHASEB_G1_20261202/results/bundle/965ff065e490.bundle, 72,576,338 bytes | 064d3ab57b81b088b4eaa14098d087ff0dda9d3d8db4fba367020d297416b646 |

prepare.py is GATE_NEGATT4's prepare.py with only the label, folders and job name changed (same pin, lock, known
reds, minutes cap 105, gate cap 4,800 s, wheels from CAUSAL_LEAK_20261202's manifest). Gate cap: e9cccd28 took
2,963 s for 607 checks, 87541262 3,144 s for 611; 965ff065 holds 625 checks, so about 3,250 to 3,400 s is expected,
inside 4,800 (the most the kind allows is 105 x 60 - 900 = 5,400).

### Dry run (no --execute), about 21:40

As shipped: refused, exit 2, nothing else checked after it:

    refused: The commit is not on any refs/remotes/backup-private/ ref: its history was not scanned by the pre-push hook

With only that one test replaced (scratch script, every other rule as shipped), exit 0:

    dry run, no provider call
    manifest gate-phaseb-g1, commit 965ff065e490975e5973c8376e7cbbf4d9c8d5cc, kind gate (pin image ff79a459-6e32-4e4c-98b9-0545feb6f2eb, file system shimmer-filesystem attached, tools commit byte for byte, gate kind digest ok)
    files 5, every SHA-256 matches, no extra file; commands 1: python3 gate_job.py
    commit file list: 11117 names, none key-like; commit is an ancestor of ASSUMED-after-push refs/remotes/backup-private/lead/night-20261119 (not-yet-pushed)
    wheels 16 (4376305 bytes), every SHA-256 matches, installed from the shipped files only: anthropic==0.95.0 httpx==0.27.0
    bundle 965ff065e490.bundle: 72576338 bytes, sha256 064d3ab57b81b088b4eaa14098d087ff0dda9d3d8db4fba367020d297416b646, git bundle verify ok
    instance gpu_1x_a10 in us-east-1, minutes cap 105, price 1.2900 USD/h from provider_inventory.json (0.20 days old)
    worst case 2.2575 USD (cap x price); guard forecast 2.9348 USD (x1.3); step limit 50.00 USD (D-1164): within
    remaining-spend limit and the ledger are checked by the guard at the launch itself
    remote script 5259 bytes, pinned digest ok; hashes for 22 uploads

After the backup push the shipped dry run must print the same lines with the real backup-private ref and tip.

## 3. Money

- Minutes cap 105 on one A10 at 1.29 USD an hour: worst case 2.26 USD, guard forecast 2.93 USD, cap 3 USD (as both
  gates of today), inside the 50 USD step pre-approval (D-1127).
- PLAN_750 item 10 reserves G1 at worst 2.52 (cap 4.40) inside R = 6.59; the dry run's 2.26 is below that.
- Expected: about 1.4 to 1.5 USD (e9cccd28 billed 63 min, 1.35 USD; 87541262 billed 68 min, 1.46 USD).
- Forecast line for DECISIONS before the launch: "Launch: rented full gate G1 (suite_launch kind gate) on 965ff065,
  phase B tree, one A10 at 1.29 USD an hour; about 1.4 to 1.5 USD expected (minutes cap 105: worst 2.26, guard
  forecast 2.93), cap 3 USD, within the 50 USD step pre-approval and PLAN_750 R; expected 65 to 75 billed minutes."
  Add the guard's spend and running-machine reading of that minute and rule (a) committed + cap + 3 <= 750.

## 4. When G1 may open

- 965ff065 (or the commit G1 binds) is on backup-private, and the shipped dry run exits 0.
- D-1232: at most 4 loop machines at once. The guard refuses the `--execute` before any instance while 4 run
  (at 21:35:56, 8 ran). The lead starts G1 only when the guard admits it (3 or fewer running) and PLAN_750 rules
  (a) and (b) admit it. A launch the guard refuses creates no instance; the start file then leaves started.txt with
  the exit line, and a retry needs that file renamed aside (for example started.txt.refused_HHMM) by the lead.
- PLAN_750 L1 also lists the phase B re-seal beside G1; they may run in parallel, but each is one machine against
  the 4-machine limit.

## 5. Start file (CRLF, for docs/loop/private/role_starts/start_gate_phaseb_g1.cmd)

Write it with CRLF line ends (memory: start-files-crlf) and check it with tools/loop/role_start_check.py.

```bat
@echo off
rem Rented full gate G1 for phase B (D-1192, D-1218, PLAN_750 item 10): tools/loop/suite_launch.py, kind gate, one A10. No seal, no admit, nothing heavy on the laptop.
rem Tested commit 965ff065e490975e5973c8376e7cbbf4d9c8d5cc (lead tip 21:37: phase B 0e6d86ee, INFRA-059 25bf3eb5, gate fixes dd4464ac and cd05a567, D-1232 guard).
rem BEFORE LAUNCH: 965ff065 must be on backup-private (tools/loop/backup_private.py); tools commit d05f8c982a3d1bff05e385d7e061f74fa876150d is on backup-private gate/tool. The dry run refuses otherwise.
rem Manifest external/s05/GATE_PHASEB_G1_20261202/manifest.json (SHA-256 fc8738d1e3afe9124632109d8ad811956f105841d708de349d353356c13908ca); snapshot docs/loop/private/runner_snapshots/20261202_gate_phaseb_g1:
rem   gate_job.py 12c0bb8f, light_remote.py 749f25de (tools commit's), pin.json 56eedc87, install.lock 2e585327, job_spec.json 1500888c (expected failing the 11 known reds, gate cap 4,800 s).
rem D-1232: at most 4 loop machines at once; start only when the guard admits it (3 or fewer running). A guard refusal opens no instance; rename started.txt aside before a retry.
rem Money: minutes cap 105 at 1.29 USD an hour: worst 2.26 USD, guard forecast 2.93 USD, cap 3 USD; expected about 1.4 to 1.5 USD.
rem Read: results job_report.json gate.failing_matches_expected, failing_not_expected, expected_not_failing.
cd /d <USER_HOME>\local\shimmer-deployment
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
if not exist output\light_runs\GATE_PHASEB_G1_logs mkdir output\light_runs\GATE_PHASEB_G1_logs
if exist output\light_runs\GATE_PHASEB_G1_logs\started.txt (echo phase B gate G1 was started already: stop & exit /b 2)
findstr /c:"965ff065e490975e5973c8376e7cbbf4d9c8d5cc" external\s05\GATE_PHASEB_G1_20261202\manifest.json >nul || (echo the manifest names another commit: stop & exit /b 2)
for %%P in (proof_gate_kind proof_gate_job proof_gate_launch) do (
  py -3.12 -X utf8 tools/loop/suite_launch_checks.py %%P >> output\light_runs\GATE_PHASEB_G1_logs\checks.log 2>&1
  if errorlevel 1 (echo suite_launch_checks %%P failed: stop & exit /b 2)
)
py -3.12 -X utf8 tools/loop/suite_launch.py external/s05/GATE_PHASEB_G1_20261202/manifest.json > output\light_runs\GATE_PHASEB_G1_logs\dry_run.log 2>&1
if errorlevel 1 (echo dry run refused, see output\light_runs\GATE_PHASEB_G1_logs\dry_run.log: stop & exit /b 2)
echo start %DATE% %TIME% > output\light_runs\GATE_PHASEB_G1_logs\started.txt
py -3.12 -X utf8 -u tools/loop/suite_launch.py external/s05/GATE_PHASEB_G1_20261202/manifest.json --execute > output\light_runs\GATE_PHASEB_G1_logs\launch.log 2>&1
echo exit %ERRORLEVEL% %DATE% %TIME% >> output\light_runs\GATE_PHASEB_G1_logs\started.txt
```

If G1 binds a later commit: move this manifest and snapshot aside (as GATE_E9CCCD28 kept manifest.tools_fb768cc9.json),
run `py -3.12 -X utf8 external/s05/GATE_PHASEB_G1_20261202/prepare.py --commit NEW_SHA --tools-commit d05f8c982a3d1bff05e385d7e061f74fa876150d`
(it refuses while either exists), and replace the full id and manifest hash in the start file.

## 6. What G1's result must show

Read only `job_report.json` (gate block); the gate log stays on the file system.

- `failing_matches_expected` true: the failing set is exactly the 11 known reds 28, 31, 118, 121, 146, 193, 257,
  325, 333, 338, 348 (parity held on e9cccd28 at 16:35). `failing_not_expected` empty. Any known red in
  `expected_not_failing` is a check now green, reported, not a failure.
- Must PASS, named one by one in the result line:
  - the checks left for the rented gate (16:28 note): 320, 331, 394, 620, 420, 421, 422, 423, 424;
  - phase B: 822, 823, 824, 825 to 836;
  - INFRA-059 append (D-1218): 2, 5, 77, 86, 277, 818 to 821;
  - D-1232 guard: 465 (runs tools/loop/spend_limits_checks.py, proof 5 the 4-machine rule);
  - the four reds of the 87541262 gate, fixed on the lead: 292, 339, 395, 530.
- Skips as before: 1, 145, 306, 310, 341 (292 was a skip on e9cccd28; on this tree it must PASS).
- `timed_out` false; total about 625 (625 check functions in verify_session1.py at 965ff065; 611 at 87541262).
- If G1 is red beyond the 11, or a gated file changes after 965ff065, G2 (minutes cap 95, PLAN_750) follows.

## 7. Re-seal of sealed-not-run bundles

**Answer: no sealed bundle needs a re-seal for anything now planned, and none can be launched as it stands.**

Evidence (read-only scan, 2 Dec about 21:46, scratch scripts sealed_scan2.py; names, commits and hashes only, no
reply or key read):

- Every folder under `external/` holding `seal.json` and `execution_manifest.json` (depth 5; none under `output/`)
  was read: **718 sealed bundles**. Their `local_control_hashes` were compared with the files on disk now.
  **All 718 fail their controller binding**: each differs on at least 10 bound files (cloud_reference_spend.py,
  cloud_run_common.py, cloud_run_watchdog.py, instance_reaper.py, keep_awake.py, loop_budget_guard.py,
  ordinary_final_watchdog.py, run_remote_experiment.py, shared_paths.py, standing_orders_check.py). So any of them
  refuses at `execute()` with "Controller source changed" before an instance exists. This held before phase B:
  loop_budget_guard.py and instance_reaper.py changed at 13:30 today (c53b10e1, 30cde59b), and again at 21:37
  (965ff065, D-1232).
- **None was sealed after 1 Dec 13:07**, and none has phase B in its source commit (0e6d86ee is an ancestor of
  none of them). The newest are the order-85 seal jobs NEW_SEMTAB_MICRO, NEW_ST_BIG and NEW_CD_FRESH60 (1 Dec, source
  e9cccd28) and the BETA_CD_VAL and BETA_ST_A bundles (1 Dec, e9cccd28). 182 bundles sit at e9cccd28; the rest are
  older trees (426ef44c 85, d12da1cd 67, 01ae4f9f 58, 1277050c 41, 26d13e31 39 and others).
- 639 of the 718 have no `run*` folder beside them. That is not "waiting to run": since rule 18 (laptop admits
  stopped) and D-1206 no arm runs through the sealed controller launch. Development arms run through the light
  path (`tools/loop/light_run.py`) from a commit, and the sealed sets (BETA_*, CD_FRESH_60, NEW_*) are read
  through `light_run.sealed_set_items` from `request/seal_request.json` only. That path checks the set's commit, the
  pin, the install lock, the asset archive and `seal_workloads.tar`, **not** the controller hashes. Today's 2 Dec
  ContraDoc seal never made a bundle (refused 16:52 and 16:58; D-1206: request written with lead-tip tooling, no
  rented seal).

What this means for "re-seal of sealed-not-run bundles" (D-1192, D-1218, PLAN_750 item 4):

1. No existing bundle is re-sealed. They are stale by CONTROLLER-BINDING (since well before phase B, and again
   after D-1232's guard change) and are never launched. Re-sealing old trees would not carry phase B anyway, since
   a seal pins its own source commit's runtime.
2. Light-path sealed sets at e9cccd28 keep running as they are (the frozen plain-Shimmer baseline,
   QUOTE-CHECKED-A). They do not carry phase B; a sealed set runs at another commit only through a declared entry in
   `config/sealed_set_variants.json` (check 824), not by a re-seal.
3. Phase B's development validation (PLAN_750 items 4 and 5, machine P) runs unsealed through the light path from
   the gated commit (rule 18, RULES_20261201 G-20261201-1620 A5), carrying "tree not yet gated" until G1 passes.
   The re-seal slot in PLAN_750 (suite, minutes 40, cap 1.68, worst 1.0) is not needed for it. It can be released
   from R, or kept unused.
4. A fresh seal is due only when a **final pre-registered sealed reading** with phase B is planned. It is then
   made at the commit G1 (or G2) passed, so it carries phase B, INFRA-059 and the D-1232 guard together (as D-1232
   says, one seal covers both). On the sealed route the bound tree's guard must also read the limits in force, so
   the D-1206 block (bound config at the old remaining limit) does not apply to a tip at or after 965ff065.

Suggested DECISIONS line: "Phase B re-seal: none needed. All 718 sealed bundles under external/ (newest 1 Dec 13:07,
none with phase B) already fail their controller binding and are never launched. Development arms run through the
light path (rule 18, D-1206). A fresh seal is made only for a sealed reading, at G1's commit."
