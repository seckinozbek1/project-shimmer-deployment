# Retired mechanisms inventory (Lambda, Google Drive, laptop WSL and Docker), 10 December 2026

Read-only inventory. Nothing was changed, disabled, deleted or called over the network while making it.
Sources: `schtasks /query /fo csv /v`, the two Claude Code settings files and their hooks, Grep over
`tools/`, `scripts/`, `config/`, `docs/loop/private` (top-level code only), `.claude/`, a static parse of
`scripts/verify_session1.py` (the gate was not run), the rule files, the skills folders, `wsl -l -v`,
`Get-Process`, the HKCU Run key and the private trace files (`reaper_status.json`, `mechanism_trace.jsonl`,
`backup_log.jsonl`, read for counts and times only). No credential, token or key value was opened or printed.

Status words used below:
- RETIRED: belongs only to a retired route; cut it.
- ADAPT: still needed (for RunPod, for OneDrive backups, or for the loop itself); rewrite provider-neutral
  or point at OneDrive instead of cutting.
- SHARED: used by retired and live code; keep the live part, cut only the retired branch. Live users named.

Cut order positions: T = trigger, C = code, K = config, R = references (rules, docs, skills).

## 0. Findings that change the plan

1. **Google Drive is still being written every day.** Task `ShimmerDriveBackup` ran at 10 Dec 06:00 and
   uploaded `output/supervisor_review_20261202` to `G:\My Drive\Shimmer_backups\parts_20261210\` (trace
   `drive_paced cloud_confirmed`). Google Drive for desktop is running (two `GoogleDriveFS` processes), mounts
   `G:` and holds a 6.58 GiB cache in `%LOCALAPPDATA%\Google\DriveFS`.
2. **The backup coverage check counts only Google Drive archives, not OneDrive ones.** `backup_coverage.py`
   reads `G:/My Drive/Shimmer_backups` (hardcoded in `default_paths`) and the tools `drive_archive`,
   `drive_external`, `drive_backup` (`DRIVE_TOOLS`). `onedrive_archive.py` says so itself ("backup_coverage
   does not yet count these lines"). Only 1 `onedrive_archive` line is in `backup_log.jsonl` against 625
   `drive_archive` lines. **No scheduled task runs `onedrive_archive.py`.** If Drive is emptied before
   coverage and the restore drill are moved to OneDrive, every drive-only part will show NOT COVERED, the
   daily coverage task will write ALERT.md every day, and the drill's `drive` kind will fail.
3. **The Lambda API is still called every 5 minutes, and the call succeeds.** `ShimmerLoopReaper` lists
   instances through `lambda_experiment_provider` with the credential from the key file outside the repo.
   Its last run (10 Dec 13:41) returned `listed 0, error None`. So the Lambda API key is still valid. The
   provider SSH keys and the filesystem were deleted on 10 Dec (the `fs_delete_*_result_20261210*.json`
   records), but the API key itself still works. Revoking it in the Lambda console is a manual step the
   operator has to do.
4. **A hidden second trigger for Lambda launches.** `ShimmerLaunchChain` is disabled, but
   `mechanism_watchdog.py` (enabled, every 15 min) runs `launch_chain.waiting` over every launch folder with a
   `chain.json` (48 of the 211 folders in `external/s05`). If any step there turns ready for more than 5
   minutes, the watchdog starts `launch_chain.py` for real, and that runs a folder's `launch.py`, which calls
   Lambda. With the key still valid, that launch could get through. Today `late: []`.
5. **Rule conflict.** RULES_20261201.md rule 17 says deletion never touches "Drive". Emptying Google Drive
   needs that rule amended first (OneDrive is already named as never-delete in the 9 Dec note).
6. **WSL and Docker are half removed.** `wsl -l -v` still lists `Ubuntu` and `docker-desktop`, both Stopped.
   Ubuntu's registered BasePath exists but has no `ext4.vhdx`. Docker Desktop is still installed and keeps
   its Run key (disabled in StartupApproved), and `%LOCALAPPDATA%\Docker\wsl` still exists. Two gate legs
   and the controller rehearsal still call `wsl.exe -d Ubuntu`. They skip when the shell fails, so the
   effect is lost coverage, not a red gate.
7. **Spend reading.** The reaper reports total Lambda spend 783.94 USD, above the 750 USD hard limit named in
   CLAUDE.md. RULES rule 4 says the limit was "Lifted 9 Dec". Nothing more is launching, so this is a
   record to reconcile, not a block.

## 1. Windows scheduled tasks

Action lines are as `schtasks` prints them (no token-like values were present). "pyw" means
`C:\WINDOWS\pyw.exe -3.12 -X utf8`.

| Task | State | Schedule | Action | Touches | Status | Cut |
|---|---|---|---|---|---|---|
| ShimmerDriveBackup | Enabled, ran 10 Dec 03:30 (exit 0) | daily 03:30 | pyw `tools/loop/drive_paced.py` | writes `G:\My Drive\Shimmer_backups`, reads the DriveFS metadata DB, `backup_log.jsonl`, ALERT.md | RETIRED (replace with a OneDrive task, see 7.2) | T1 |
| ShimmerLoopReaper | Enabled, every 5 min | one time, repeat 5 min | `anaconda3\pythonw.exe tools/loop/instance_reaper.py` | Lambda API (list, terminate), budget ledgers, `reaper_status.json`, salvage folder, FOR_SECKIN | ADAPT (provider-neutral reaper for RunPod; disable while no provider exists) | T1 |
| ShimmerLoopSessionEnd | Enabled, event trigger (sign-out) | on event | `anaconda3\pythonw.exe tools/loop/session_end_salvage.py --event-id $(eventId)` | Lambda API terminate via the reaper; last result -1073741205 (killed at shutdown) | ADAPT (SALVAGE-A for RunPod) | T1 |
| ShimmerLaunchChain | Disabled (last 4 Dec) | every 3 min | pyw `tools/loop/launch_chain.py` | launch folders' `launch.py` (Lambda) | RETIRED as a Lambda chain; ADAPT later if RunPod uses a chain | T1 (delete) |
| ShimmerMechanismWatchdog | Enabled, every 15 min | repeat 15 min | pyw `tools/loop/mechanism_watchdog.py` | reads traces; can START `launch_chain.py`; expects `drive_backup` and `reaper` freshness | SHARED (live: resource, backups, recovery, sync/handback/promise watches). Cut its drive_backup, reaper and launch-chain rules | T2 (code change, task stays) |
| ShimmerBackupCoverage | Enabled, daily 05:00, last result 1 (faults) | daily | pyw `tools/loop/backup_guarded.py coverage` | `backup_coverage.py`: git backup repo, `G:/My Drive/Shimmer_backups` by stat, local manifests | ADAPT (count OneDrive) | T2 (keep, change code) |
| ShimmerRestoreDrill | Enabled, daily 05:30, PASS today | daily | pyw `tools/loop/backup_guarded.py drill` | `restore_drill.py`: git and Drive archives into `shimmer-scratch` | ADAPT (drill a OneDrive archive) | T2 |
| ShimmerRecordsBackup | Enabled, every 3 h | repeat 3 h | pyw `tools/loop/backup_guarded.py records` | private git backup remote | SHARED (live; imports backup_coverage) | keep |
| ShimmerBranchBackup | Enabled, hourly | repeat 1 h | pyw `tools/loop/backup_guarded.py branches` | `backup-private` remote | live, not tied to a retired route | keep |
| ShimmerResourceReading | Enabled, every 30 min | repeat 30 min | pyw `tools/loop/resource_reading.py` | imports `launch_floors.margin_gib` | SHARED (live) | keep |
| ShimmerLoopRecovery | Enabled, every 10 min | repeat 10 min | pyw `tools/loop/checker_tasks.py recovery` | heartbeats only; text names "Lambda machines watched by ShimmerLoopReaper" | SHARED (text only) | R |
| ShimmerDiskSweepDaily | Enabled, daily 06:00, last result 1 | daily | pyw `tools/loop/checker_tasks.py disksweep` | `disk_sweep.py` | live (exit 1 cause not determined) | keep |
| ShimmerPanelFreshness, ShimmerComplianceCheck, ShimmerFollowthroughCheck, ShimmerCheckerCheck, ShimmerChainBoard | Disabled since 22 Nov | various | pyw `panel_freshness.py alert`, `checker_tasks.py compliance/followthrough/checkercheck`, `chain_board.py` | ChainBoard reads launch chains (Lambda); others not route-tied | ChainBoard RETIRED; the others out of scope | T1 (delete ChainBoard) |
| ShimmerFreezeTag | Disabled | one time | pyw `tools/loop/freeze_tag.py external/s05/ROUTE_GATE_F_f1d58f93 v1.0-alpha-freeze-f` | route G (Lambda gate arm) folder | RETIRED one-shot | T1 (delete) |
| ShimmerDevCdAfter, ShimmerNuntAfter, ShimmerUntContradocAfter | Disabled | one time, repeat 5 min | pyw `external/s05/<folder>/launch.py after` | Lambda launch folders (`launch.py` holds 16 to 25 Lambda/launch markers) | RETIRED one-shots | T1 (delete) |
| ShimmerUntContradocPrepare, ShimmerUntScitabPrepare, ShimmerUntScitabAfter | Disabled, last results 2, 2, 1 | one time | pyw `external/s05$d\build.py` (unexpanded `$d`, broken) | none (broken) | RETIRED one-shots | T1 (delete) |
| ShimmerDevpStart, ShimmerNscoreStart, ShimmerNcloudRun, ShimmerNcmpbBuild, ShimmerNcmpbAfter | Disabled since 21 to 22 Nov | one time | pyw `external/s05/*.pyw` | no Lambda markers found in the scripts; route not determined | stale one-shots, not proven Lambda | T1 (delete as stale, owner's call) |
| ShimmerBScore | Disabled | one time | `pyw.exe -3.12 shimmer-roles/_xfer/lead_to_B/bscore/run_bscore.pyw` | role B scoring; 1 launch marker | stale one-shot, route not determined | T1 (owner's call) |
| OneDrive Startup / Reporting / Standalone Update | Enabled | logon, hourly | Microsoft OneDrive | OneDrive sync app | live, OneDrive app (not Shimmer) | keep |

The registrar `tools/loop/register_mechanism_tasks.ps1` (K/C) re-creates ShimmerLaunchChain,
ShimmerDriveBackup, ShimmerBackupCoverage, ShimmerRestoreDrill and others. Disabling a task without editing
this script lets it come back the next time someone re-registers. Cut it in the same commit as the triggers.

## 2. Claude Code settings and hooks

| Item | Path | Trigger | Retired route? | Status | Cut |
|---|---|---|---|---|---|
| PreToolUse command guard | `.claude/settings.json` -> `tools/loop/command_guard.py` | every Bash/PowerShell/Read/Grep/Glob/Edit/Write | No Lambda, fs_delete or Drive rules found; `wsl` appears only in its list of shell feeders (generic) | live, keep | none |
| RemoteTrigger and ArtifactData allow hooks | `.claude/settings.json` -> `remote_trigger_allow.py`, `panel_write_allow.py` | tool calls | no | live | none |
| SessionStart, PreCompact, PostToolUse, Stop, UserPromptSubmit hooks | `.claude/settings.local.json` -> `session_start.py`, `precompact.py`, `inbox_hook.py`, `progress_request_hook.py`, `stop_guard_hook.py` | session events | none of them names Lambda or Drive | live | none |
| statusLine | `tools/loop/statusline.py` | every 60 s | no | live | none |
| deny rules `docker push *`, `docker login *` | `.claude/settings.local.json`, `.claude/start_loop.ps1` | permission check | Docker (harmless deny) | RETIRED wording, harmless | R (optional) |
| Global hooks | `<USER_HOME>\.claude\settings.json` | all events -> `.orca/agent-hooks/claude-hook.cmd` | no Shimmer, Lambda or Drive tooling | not in scope | none |
| `.claude/commands/night.md` | project command | operator | names a `docker` git branch (history, not a Docker runtime) | leave | none |

No hook calls Lambda or Drive tooling directly. Lambda reaches Claude Code sessions only through the
scheduled tasks above and through what the lead runs by hand.

## 3. Tools and scripts

### 3.1 Google Drive

| Mechanism | Path | Trigger and callers | Touches | Status | Cut |
|---|---|---|---|---|---|
| Paced Drive uploader | `tools/loop/drive_paced.py` | ShimmerDriveBackup; `after_backup_coverage.py`; checks 576, 642 | `G:\My Drive\Shimmer_backups`, DriveFS SQLite metadata, ALERT.md | RETIRED | C |
| Drive archiver | `tools/loop/drive_archive.py` | drive_paced; **imported by `onedrive_archive.py`** (its `gather`, leave-out rules, member hashing); checks 431, 471, 575, 640, 641 | Drive folder, local manifests | SHARED. Live user: `onedrive_archive.py`. Move `gather` and the leave-out rules into a neutral module (e.g. `archive_parts.py`), then cut the Drive writer | C (after the move) |
| Backup coverage | `tools/loop/backup_coverage.py` | ShimmerBackupCoverage via `backup_guarded.py`; imported by backup_records, restore_drill, working_store, onedrive_archive (`cov.walk`, `cov.manifest_dir`), drive_* | git backup repo, `G:/My Drive/Shimmer_backups` by stat, `shimmer-drive-manifests` | ADAPT: count `onedrive_archive` lines (QuickXorHash-verified) as the second backup; drop `drive` path, `DRIVE_TOOLS`, `drive_stat`, cloud-only bits | C |
| Restore drill | `tools/loop/restore_drill.py` | ShimmerRestoreDrill; checks 432, 578 | reads Drive archive (cloud-only guard) | ADAPT: drill one OneDrive archive through a read-only `rclone cat` or copy into scratch | C |
| Guarded backup wrapper | `tools/loop/backup_guarded.py` | 4 tasks | runs jobs, ALERT.md | SHARED (records, branches live). Docstring says "drive-only roots" | C (small) |
| After-coverage helper | `docs/loop/private/after_backup_coverage.py` | by hand | reads `drive_paced` trace lines | RETIRED | C |
| Mechanism watchdog Drive rule | `tools/loop/mechanism_watchdog.py` (`drive_backup` expects a `drive_paced cloud_confirmed` line every 24 h) | ShimmerMechanismWatchdog | trace | ADAPT: expect an `onedrive_archive` verified line instead | C |
| fs_offload Drive branch | `tools/loop/fs_offload.py` (53 Drive or rclone hits; `GD_src_size` manifests) | by hand (done 9 to 10 Dec); check 849 | Lambda FS to OneDrive and Google Drive via rclone | RETIRED (one-shot job finished) | C |
| Laptop disk offload | `tools/loop/laptop_disk_offload.py` | by hand (done 9 Dec) | Docker and Ubuntu vhdx to OneDrive with rclone | RETIRED one-shot (keep result records) | C |
| standing_delete Drive markers | `tools/loop/standing_delete.py` + `config/standing_delete.json` `drive_markers` | by hand; check 711 | never-delete list | ADAPT: replace Drive markers by OneDrive markers | K |

### 3.2 OneDrive (the live backup route)

| Mechanism | Path | Trigger | Status |
|---|---|---|---|
| OneDrive archiver | `tools/loop/onedrive_archive.py` (remote `od`, `DEST od:Shimmer-backup/laptop-parts`; rclone from PATH or `%LOCALAPPDATA%\rclone-bin`) | **none: no scheduled task, run by hand only** | ADAPT: needs its own daily task (replacing ShimmerDriveBackup) and a gate check; it is today covered only by `onedrive_archive_checks.py`, which the gate does not run |
| QuickXorHash | `tools/loop/quickxor.py` | imported by onedrive_archive, laptop_disk_offload | live, keep |
| rclone config | `%APPDATA%\rclone\rclone.conf` (exists; not opened) | read by rclone | live (holds the `od` remote and probably a Google Drive remote; remove the Drive remote when Drive is retired) |

### 3.3 Lambda

Lambda-only tools (provider API, ssh/scp to an instance, the Lambda filesystem). All RETIRED unless marked.

| Group | Paths | Callers and gate | Status | Cut |
|---|---|---|---|---|
| Provider adapter | `tools/lambda_experiment_provider.py` (`https://cloud.lambda.ai/api/v1/`) | imported by 16 modules (fs_listing, light_run, lambda_snapshot, ordinary_final_cloud, seal_route, seal_route_driver, run_remote_experiment, console_cloud_inventory, preflights, status) | RETIRED. RunPod gets its own adapter | C (last) |
| Termination client | `tools/cloud_run_watchdog.py` (reads the credential name `LAMBDA_API_KEY`) | reaper, fs_delete, lambda_snapshot, deploy_cloud_run, prepare_*, controller | RETIRED | C |
| Reaper | `tools/loop/instance_reaper.py` | ShimmerLoopReaper; imported by loop_budget_guard, session_end_salvage, standing_orders_check (orders 3, 35), seal_route*, ordinary_final_*, asset_build, storage_accrual check 709, reaper_proof | ADAPT. The ledger, budget and salvage logic is provider-neutral; the provider listing is Lambda. Split into a neutral core plus a provider plug-in; RunPod plug-in comes later | T1, then C |
| Session-end salvage | `tools/loop/session_end_salvage.py` | ShimmerLoopSessionEnd; check 348 | ADAPT with the reaper | T1, C |
| Budget guard | `tools/loop_budget_guard.py` (no provider call; price handed in) | every launch path; checks 465, 500, 501, 517 | ADAPT (keep; feed RunPod prices) | keep |
| Spend limits | `config/loop_spend_limits.json` | budget guard | ADAPT (provider-neutral "rented machine" limit) | K |
| Launch chain | `tools/loop/launch_chain.py`, `chain_board.py`, `prior_parts.py` | ShimmerLaunchChain (disabled), ShimmerChainBoard (disabled), **mechanism_watchdog start rule**; checks 517, 697 to 699, 705, 706 | RETIRED for Lambda folders; NEG-READING-A checks 697 to 699 use its reading-check leg (keep that leg) | T2 (watchdog rule), C |
| Light path | `tools/loop/light_run.py`, `light_remote.py`, `gate_job.py`, `leakage_job.py`, `suite_launch.py` | adapter_lora launch tools, al1/demo241 launch plans; checks 818 to 821, 824 (QUOTE-CHECKED-A), CONTROLLER-BINDING and rule 18 name it | ADAPT: the light path is the development-run route; RunPod needs the same contract (commit-bound code, provenance file). New RunPod tool, then retire the Lambda transport | C (after RunPod tool) |
| Filesystem tools | `tools/loop/fs_listing.py`, `fs_trim.py`, `fs_offload.py`, `fs_delete.py`, `lambda_snapshot.py`, `working_store.py`, `upload_losses.py`, `asset_copy_launch_check.py` | checks 350, 395, 504, 661, 849; seal_route_driver imports fs_listing | RETIRED (the filesystem is deleted) | C |
| Step cost | `tools/loop/step_cost.py` | fs_trim, suite_launch, working_store; checks 500, 501 | ADAPT (STEP-COST-A is a useful rule; price from RunPod inventory) | C |
| Launch floors | `tools/loop/launch_floors.py` + `config/launch_ram_floors.json`, `config/laptop_disk_floor.json` (`lambda_launch_floor_gib`) | launch_chain, seal_route_driver, **resource_reading (live)**; checks 521, 530, 707 | SHARED. Live: `margin_gib` for LAPTOP-DISK-A. Rename the lambda keys, drop "where: lambda" entries | K |
| Sealed cloud run path | `tools/ordinary_final_cloud.py`, `ordinary_final_bound_cloud.py`, `ordinary_final_run.py`, `ordinary_final_watchdog.py`, `ordinary_final_status.py`, `ordinary_final_live.py`, `ordinary_final_*_preflight.py`, `ordinary_final_v3_*`, `ordinary_final_retry_cloud.py`, `deploy_cloud_run.py`, `prepare_cloud_run.py`, `cloud_run_remote.py`, `cloud_run_observer.py`, `seal_route.py`, `seal_route_driver.py`, `asset_build.py`, `image_layers.py`, `run_remote_experiment.py`, `prepare_remote_experiment.py`, `console_cloud_inventory.py` | checks 292, 338, 339, 340, 460 to 465, 505, 506, 511 to 514, 520, 521, 525 to 528, 660, 707, 797 to 799 | ADAPT the contracts (sealed, bound, re-verified runs; SEALED-RUN-A, ROUTE-S-A, ASSET-BUILD-A, IMAGE-A, GATE-ARM-A) on RunPod with new tools; RETIRE the Lambda transport once the RunPod path passes its own checks | C (late) |
| Sealer | `tools/prepare_ordinary_final_run.py` | imported by many non-cloud checks (262, 274, 277, 280, 286, 287, 311, 321, 325, 546, 689, 800 to 804) | SHARED. Sealing is not Lambda-specific; only its image-region and provider parts are. Keep | C (Lambda branches only) |
| Shared helpers | `tools/cloud_run_common.py` | 81 tools and 9 scripts (console, desk, embed checks) use `no_window` (HIDDEN-A), `require`, `digest`, `write_json` | SHARED. Keep; move Lambda-shaped `safe_metadata` and `provider_instance` out with the adapter | C (small) |
| Old experiment scripts | `tools/*_remote.py` (auditor_*, checkpoint120*, producer_v3, first/second_tuning), `prepare_auditor_*`, `producer_v3_prepare.py`, `report_*`, `analyze_*` | none live (September to October history) | RETIRED; move to `scripts/archived/` or `tools/archived/` rather than delete (they explain old results) | C |
| Cloud config | `tools/cloud_run/*.json`, `config/cloud_forecast_basis.json` (gpu_1x_a10 us-east-1), `config/reaper_silence.json`, `config/working_store.json` | sealer, console cloud mode, reaper | RETIRED or ADAPT with their owners | K |
| Where-work-runs checks | `scripts/where_work_runs_checks.py` (`LAMBDA_HOST`, `LAMBDA_MOUNT`, ...), `scripts/console_cloud_checks.py` | checks 502, 503, 338 | ADAPT (NO-WEB-LOCAL-A must hold on RunPod too: rename to a neutral rented-host profile) | C |
| Standing orders checker | `tools/loop/standing_orders_check.py` | order 3 (Lambda budget from reaper), order 35 (reaper ran) | ADAPT with the reaper | C |

### 3.4 Laptop WSL and Docker

| Mechanism | Path | Trigger | Status | Cut |
|---|---|---|---|---|
| Controller rehearsal | `tools/ordinary_final_rehearsal.py` (`wsl.exe -d Ubuntu`) | by hand | RETIRED on the laptop (no Ubuntu disk). A RunPod rehearsal would run on a pod | C |
| Transport retry leg | `tools/transport_retry_checks.py` `linux_runner` | gate check 707 | ADAPT: falls back to "skipped" now; say so in the check or use Git Bash | C |
| Image checks dash runner | `tools/ordinary_final_image_checks.py` `dash_runner` (`wsl -d Ubuntu -- dash`) | image checks (gate group 797 to 799 range; exact check not confirmed) | ADAPT: same as above | C |
| Docker image measurement | `tools/image_layers.py` (`sudo docker save/load/run` on the instance) | sealed runs | runs on the rented machine, not the laptop. ADAPT for RunPod | C |
| Ubuntu disk compaction | `docs/loop/private/compact_ubuntu_disk.ps1` | by hand | RETIRED | C |
| Container files | `Dockerfile`, `.dockerignore`, `tools/entrypoint.sh`, `tools/container_offline_probe.py` | check 252 (`RUN python scripts/ship_gate.py`), RULES rule 8 (one container image digest) | ADAPT (still needed: RunPod pods run a container image) | keep |
| Launcher WSL guard | `scripts/launcher_checks.py` | gate | avoids the WSL bash; no dependency | keep |

## 4. Gate checks that execute retired tooling

From a static parse of the CHECKS list (638 entries) following imports and script names one level deep. A
check can still reach retired code by a path this parse did not follow, so confirm in the cut commit by
running the gate in a worktree (not on the laptop main checkout).

**Drive only (retire or rewrite for OneDrive), 13 checks:**
- 430 Backup coverage names every part not held by the git or Drive backup (rewrite: OneDrive)
- 431 Drive archives are hashed twice, leave out links and credentials, and delete nothing (rewrite for onedrive_archive)
- 432 The restore drill restores both backups outside the checkout and matches every hash (rewrite)
- 470 Role exchange folders and negotiation sets are covered by Drive archives only, never by git (rewrite: OneDrive only)
- 471 A drive-only part's Drive archive logs counts, sizes and hashes only (rewrite)
- 575 drive_archive verifies by stream hash and os.stat size, never reading Drive (retire; the OneDrive tool verifies by QuickXorHash listing)
- 576 drive_paced confirms with the MD5 recorded at write time (retire)
- 577 backup_coverage reads the upload log, local manifest copies and stat only (rewrite)
- 578 restore_drill refuses a cloud-only archive above the declared limit (retire or rewrite)
- 640, 641, 642, 643 Drive upload pause floor (retire, or rewrite if the OneDrive job keeps a disk pause; it streams, so a floor may not be needed)

**Lambda only (retire with the code), about 30 checks:**
350, 395, 460, 461, 462, 463, 464, 502, 503, 504, 505, 506, 511, 512, 513, 514, 517, 520, 521, 525, 526,
527, 528, 530, 660, 661, 705, 706, 711 (Lambda part), 849.

**Lambda path but the rule survives on RunPod (adapt, do not just delete), about 20 checks:**
- 292 every child process the controller path starts runs with no window (HIDDEN-A; keep for any controller)
- 338, 339 cloud console mode (CLOUD-CONSOLE-A)
- 340 live view (LIVE-VIEW-A)
- 348 session-end salvage (SALVAGE-A)
- 349 every standing order is checked (orders 3 and 35 read the reaper)
- 465, 500, 501 spend limits and step cost
- 707 ssh/scp retry, disk rule (transport)
- 709 storage accrual (reaper ledger view)
- 797, 798, 799 batch upload, image layers, constraint mask
- 818, 819, 820, 821, 824 QUOTE-CHECKED-A and sealed-set variants through `light_run`
- 697, 698, 699 NEG-READING-A (only the launch-folder leg is Lambda)

**Indirect only (import the sealer `prepare_ordinary_final_run`; keep):** 262, 274, 277, 280, 286, 287,
311, 321, 325, 546, 689, 800 to 804. Console route checks 298 to 306 import `scripts/console_cloud.py`; keep.

**WSL legs (skip silently today):** 707 (transport_retry leg), the image checks using `dash_runner`.

Each cut commit must drop or rewrite these checks in the same commit, keep the CHECKS count and the
"total is the length of CHECKS" statement consistent, and keep the gate green.

## 5. Config

| File and key | Route | Read by | Status | Cut |
|---|---|---|---|---|
| `config/drive_no_download.json` (whole file: manifest folder `shimmer-drive-manifests`, `upload_pause`, `restore_drill` limits) | Drive | drive_archive, drive_paced, backup_coverage (manifest dir), restore_drill; checks 575 to 578, 640 to 643 | SHARED: the manifest folder is used by onedrive_archive through `cov.manifest_dir`. Move that key into a neutral backup config; retire the rest | K |
| `config/drive_archive_exclusions.json` | Drive | drive_archive `gather` (so also onedrive_archive), backup_coverage | SHARED: rename to a neutral archive-exclusions file | K |
| `tools/loop/drive_archive_exclusions.proposed.json` | Drive | none | RETIRED draft | K |
| `config/backup_extra_roots.json` (`drive_only` flags, part `output/cloud_wheels/ordinary_final_cp312`) | Drive | backup_coverage, drive_archive | ADAPT: rename `drive_only` to an off-git flag for OneDrive; the `output/cloud_wheels` part no longer exists on disk | K |
| `config/standing_delete.json` (`drive_markers`, `lambda_remote_dir`, `lambda_never_prefixes`, `lambda_name_regex`) | Drive, Lambda | standing_delete; check 711 | ADAPT (OneDrive markers), RETIRE the lambda keys | K |
| `config/loop_spend_limits.json` (`counted`: "Lambda spend only") | Lambda | budget guard, standing_orders_check | ADAPT (rented-machine spend) | K |
| `config/launch_ram_floors.json` (entries `where: lambda`) | Lambda | launch_floors | ADAPT (drop Lambda step kinds, keep admit and laptop kinds) | K |
| `config/laptop_disk_floor.json` (`lambda_launch_floor_gib`, history entries) | Lambda | launch_floors (live via resource_reading) | ADAPT (rename key) | K |
| `config/working_store.json` | Lambda | working_store; check 504 | RETIRED | K |
| `config/cloud_forecast_basis.json` | Lambda (gpu_1x_a10, us-east-1) | console cloud mode | ADAPT or retire with CLOUD-CONSOLE-A | K |
| `config/reaper_silence.json` | Lambda reaper | reaper | ADAPT with the reaper | K |
| `config/neg_synth.json`, `config/neg_synth_v2.json` (decision text "run on Lambda") | Lambda | text only | R (text) | R |
| `config/constitution.json` amendment text naming Lambda (one line) | Lambda | append-only | never edited; a later amendment can note the move | R (none) |
| `config/handback_watch.json`, `config/disk_sweep.json`, `config/chain_board.json` | not route-tied (chain_board reads launch chains) | | chain_board RETIRED; others keep | K |

## 6. Rules, docs and skills

### 6.1 CLAUDE.md and docs/CLAUDE_REFERENCE.md feature blocks

| Block | Names | Proposed |
|---|---|---|
| BACKUP-NEVER-LAPSE-A (order 98) | Google Drive daily archives, drive_archive, restore drill | REWRITE: OneDrive (`od`), onedrive_archive, coverage and drill on OneDrive |
| EVIDENCE-BACKUP-A (order 101) | private Google Drive folder | REWRITE: OneDrive |
| LAPTOP-DISK-A | "the Lambda launch floor", "the Drive pause" | REWRITE: neutral launch floor, drop the Drive pause |
| PARALLEL-LAMBDA-A (order 99), SPEND-LIMITS-A | Lambda machines, persistent Lambda file system, 750 USD | REWRITE provider-neutral ("rented machines"), keep the spend rule |
| FS-TRIM-A, WORKING-STORE-A | persistent Lambda file system | RETIRE (filesystem deleted) |
| STEP-COST-A | costly Lambda step | REWRITE neutral |
| ROUTE-S-A, GATE-ARM-A, ASSET-BUILD-A, IMAGE-A, ASSET-COPY-A, EMBED-ROUTE-A, ARM-L-A, SEALED-RUN-A | sealing, gate and builds on a Lambda instance and its filesystem | REWRITE for RunPod when its tools exist; until then mark "no rented provider active" |
| LOOP-LAUNCH-A, SALVAGE-A, LAUNCH-FLOORS-A, LAUNCH-CHAIN-A, LIVE-VIEW-A, CLOUD-CONSOLE-A, PROGRESS-A | reaper, launch chain, loop instance | REWRITE provider-neutral; LAUNCH-CHAIN-A RETIRE unless RunPod uses a chain |
| CONTROLLER-BINDING (light path `tools/loop/light_run.py`) | development arms on the light path | REWRITE when the RunPod light path lands |
| NO-WEB-LOCAL-A | "on the laptop or on Lambda alike" | REWRITE: "on any rented machine" |
| NEG-SYNTH-A | labeller "run on Lambda" | REWRITE text |
| HIDDEN-A | `cloud_run_common.no_window` | keep (shared) |
| DISK-SWEEP-A, PROMISE-WATCH-A, SYNC-WATCH-A, STANDING-ORDERS-A | name launches or the reaper in passing | small text edits |

### 6.2 docs/loop/RULES_20261201.md

- Rule 4 (spend up to 750 USD on rented machines and API): neutral wording; update the figure note ("Lifted 9 Dec").
- Rule 17 (deletion never touches "Drive, git history, WSL, Docker, OneDrive"): CONFLICT with emptying Google
  Drive; amend to remove Google Drive, WSL and Docker from the never-delete list (they are retired), keep
  OneDrive. Needs the operator's decision id.
- Rules 17, 18, 25 ("rented machine", "persistent disk", "warm machine"): neutral; the persistent disk no
  longer exists, so rewrite "persistent disk" as the RunPod network volume once chosen.
- Rule 24 (stop reaches the reaper) and the evidence table rows for rules 4, 5, 17/25, 24 and the void usage
  rule: they cite `instance_reaper.py` line numbers and the lambda entries of `launch_ram_floors.json`;
  update with the reaper split.

### 6.3 docs/loop/private/STANDING_ORDERS.md

Orders that point at Lambda or Drive: 1 (image on the Lambda filesystem), 3 (Lambda budget ceilings),
34 (Lambda filesystem never deleted: now moot, RETIRE), 35 (reaper saves and stops Lambda: REWRITE neutral),
46 (checker before every Lambda launch: neutral), 68 and 77 (gate runs on Lambda as arm G: REWRITE for
RunPod), 72, 73, 91, 99 (heavy work on Lambda: neutral), 98 and 101 (Google Drive: REWRITE OneDrive),
108 (bring back only what is needed: neutral already). `standing_orders_check.py` proves orders 3 and 35
by the reaper; change them together.

### 6.4 prompts/SHIMMER_AUTONOMOUS_LOOP_2026-10-27.md

97 Lambda lines: H2, H3 (Lambda budget), H4 and H4a (reaper, list through the Lambda API), H10, Class M,
IV.3 "The Lambda budget" (price from `lambda_experiment_provider`), step 16 (build the reaper), the S10
Docker fresh-clone test, Annex A 11.2 (WSL2 sandbox option). This is the founding loop spec; do not edit it
in place. Add a dated note at its top (or in RULES) that Lambda, Google Drive, laptop WSL and laptop Docker
are retired as of 10 Dec 2026, that RunPod replaces Lambda, and that OneDrive replaces Drive.

### 6.5 Skills

| Skill | Path | Names | Proposed |
|---|---|---|---|
| scaled-build-practice | `<USER_HOME>\.claude\skills\scaled-build-practice\SKILL.md` line 60 (Lambda as the rented GPU example), line 140 ("GitHub for what fits, Google Drive for what does not") | Lambda, Google Drive | REWRITE: RunPod as the example, OneDrive for what does not fit. The `SKILL.md.kept_20261118` copy has the same lines (old copy) |
| search-before-saying-missing | `...\skills\search-before-saying-missing\SKILL.md` line 21 | Google Drive as a place to search | keep while files remain there; drop after Drive is empty |
| google-workspace (synced) | `...\skills\synced\*\google-workspace` | Google Drive connector | not a Shimmer route; leave |
| `.trash` copies | `...\skills\.trash\...` | old copies | ignore |

No skill folder exists under the project `.claude/`.

## 7. Desktop apps and leftover local state

| Item | Observed | Status | Action (owner) |
|---|---|---|---|
| Google Drive for desktop | running (2 processes since 9 Dec); Run key `GoogleDriveFS --startup_mode` (not disabled in StartupApproved); `G:` mounted (269 GB used, 131 GB free on the Drive account view); cache 6.58 GiB in 510 files | RETIRED | after Drive is emptied and the last Drive task is gone: quit the app, remove the startup entry, uninstall, then clear the cache folder |
| OneDrive app | installed, running (since 9 Dec 18:29), Run key enabled, three OneDrive tasks | live, but the backups go through rclone `od`, not the app | keep; check the app is not also syncing the backup folder to the laptop (would pull archives onto C:) |
| WSL distributions | `Ubuntu` (Stopped, registration present, `ext4.vhdx` missing), `docker-desktop` (Stopped) | RETIRED | `wsl --unregister Ubuntu` and `docker-desktop` (operator; irreversible, but the disks are already on OneDrive) |
| Docker Desktop | installed at `%LOCALAPPDATA%\Programs\DockerDesktop`; Run key present but disabled (StartupApproved 3); `%LOCALAPPDATA%\Docker\wsl` present; no `com.docker.service` | RETIRED on the laptop | uninstall (operator) |
| SSH key files | `~\.ssh\shimmer_lambda`, `shimmer_lambda.pub` (names only); `~\.ssh\config` has only `Host *` | RETIRED (the provider-side keys were deleted 10 Dec) | delete the local pair through the guarded path after a backup check |
| Lambda API key | in the credential file outside the repository (not opened); still valid (reaper listing succeeds) | RETIRED | revoke in the Lambda console, then remove the entry from the credential file |
| rclone config | `%APPDATA%\rclone\rclone.conf` (not opened) | live for `od` | remove any Google Drive remote after Drive is empty |
| Drive manifest folder | `<USER_HOME>\local\shimmer-drive-manifests` | SHARED (onedrive_archive writes its manifests here through `cov.manifest_dir`) | keep; rename later with the config |
| Budget ledger and reaper records | `docs/loop/private/budget_ledger.jsonl` (814 KB), `reaper_status.json`, `SALVAGE_REPORT_*`, `LAMBDA_*` notes, `SPEND_LIST_*`, `reaper_proof_result*.json`, two stale `budget_ledger.jsonl.lock.stale_*` | evidence | keep (H12: never delete records); the RunPod reaper can open a new ledger |
| Drive run records | `drive_paced.lock` (0 bytes, 18 Nov), empty `drive_paced_20261119*.log/.err`, `DRIVE_*` notes, `backup_coverage_history/` | evidence; the lock and empty logs are stale | keep notes; the empty files may go through the guarded path |
| Offload records | `docs/loop/private/offload/` (fs_offload runs, `google_drive_launch*.log`, `laptop_disks/rclone_*.log`, fs_delete results) | evidence | keep |
| Lambda launch folders | 211 folders in `external/s05`, 48 with a `chain.json`; one-shot tasks point at three of them | evidence; the chain.json files are live inputs to the watchdog's chain rule | keep folders; cut the watchdog rule so they are never read for launching |
| `output/cloud_wheels` | does not exist | gone | drop the `backup_extra_roots.json` part and the `shared_paths` wheelhouse reference when the sealed path is redone |

## 8. Proposed cut plan, in order

Each step is one coherent commit (or one operator action), with the gate green in a worktree before merge.

**Step 1, triggers (no code change; reversible).**
1. Disable ShimmerDriveBackup. Risk: none for OneDrive (it never ran OneDrive). Do 7.2 first or the
   same day, so a daily off-laptop archive keeps running (BACKUP-NEVER-LAPSE-A).
2. Disable ShimmerLoopReaper and ShimmerLoopSessionEnd. Risk: orders 3 and 35 turn "unable" in the standing
   orders check after 15 minutes, the watchdog reports `reaper` late, and nothing terminates a machine. Safe
   only while no rented machine can exist: revoke the Lambda key first (operator), and re-enable a RunPod
   reaper before the first RunPod launch.
3. Delete the disabled one-shot tasks: ShimmerLaunchChain, ShimmerChainBoard, ShimmerFreezeTag,
   ShimmerDevCdAfter, ShimmerNuntAfter, ShimmerUntContradocAfter, ShimmerUntContradocPrepare,
   ShimmerUntScitabPrepare, ShimmerUntScitabAfter. The five stale `.pyw` tasks and ShimmerBScore need the
   owner's word (route not proven).
4. Same commit: edit `tools/loop/register_mechanism_tasks.ps1` so it no longer registers ShimmerLaunchChain
   or ShimmerDriveBackup, and add a ShimmerOneDriveBackup line (see 7.2).
5. Operator actions: revoke the Lambda API key; stop and uninstall Google Drive for desktop only after Drive
   is emptied (step 5 below); unregister the two WSL distributions; uninstall Docker Desktop.

**Step 2, live mechanisms adapted first (must land before Drive is emptied).**
6. `mechanism_watchdog.py`: remove the launch-chain start rule and the `launch_chain` and `drive_backup`
   expectations; make `reaper` optional while no provider is active; add an `onedrive_backup` expectation.
   Same commit: LAUNCH-CHAIN-A text, the watchdog's gate check if any, STANDING_ORDERS row for the chain.
7. OneDrive as the second backup: move `gather` and the leave-out rules out of `drive_archive.py` into a
   neutral module; make `backup_coverage.py` count `onedrive_archive` lines (verified by QuickXorHash) and
   drop the `G:` path; make `restore_drill.py` drill one OneDrive archive read-only; rename
   `drive_no_download.json`, `drive_archive_exclusions.json` and the `drive_only` flag; register a daily
   ShimmerOneDriveBackup task running `onedrive_archive.py --all`; add a gate check for onedrive_archive.
   Same commit: rewrite checks 430, 431, 432, 470, 471, 577; retire 575, 576, 578, 640 to 643; rewrite
   BACKUP-NEVER-LAPSE-A, EVIDENCE-BACKUP-A, LAPTOP-DISK-A, orders 98 and 101. Risk: the coverage task
   reports faults until the first full OneDrive pass verifies every part (drive-only parts `_xfer` and `N`
   included); run one full pass and confirm COVERED before step 5.
8. Amend RULES rule 17 (decision id) so Google Drive, WSL and Docker leave the never-delete list.

**Step 3, empty Google Drive (operator, after step 2 shows COVERED on OneDrive).**
9. Empty `Shimmer_backups` on Google Drive, then quit and uninstall Drive for desktop and remove its startup
   entry and cache. Risk: deleting through the mounted `G:` while the app runs syncs deletions; do it in
   the Drive web UI or after confirming nothing else of the operator's lives in that account.

**Step 4, Lambda code (after RunPod tools exist for the parts that must survive).**
10. Retire the Lambda-only filesystem and launch tools (3.3 rows "Filesystem tools", "Launch chain",
    old experiment scripts) to an archived folder; drop checks 350, 395, 504, 661, 705, 706, 849 and the
    Lambda part of 711; keep 697 to 699 with the launch-folder leg rewritten. Same commit: FS-TRIM-A,
    WORKING-STORE-A, LAUNCH-CHAIN-A retired in CLAUDE.md and the reference; config `working_store.json`,
    `standing_delete.json` lambda keys, `chain_board.json` retired.
11. Reaper split: neutral ledger, budget, salvage core plus a provider plug-in; Lambda plug-in removed when
    the RunPod one lands. Same commit: checks 348, 349, 709, `standing_orders_check.py` orders 3 and 35,
    SALVAGE-A, LOOP-LAUNCH-A, `loop_spend_limits.json` wording, `reaper_silence.json`.
12. Light path, sealed path, console cloud mode and step cost on RunPod: build the RunPod tools, re-point
    checks 292, 338 to 340, 465, 500, 501, 707, 797 to 799, 818 to 821, 824; then retire
    `lambda_experiment_provider.py`, `cloud_run_watchdog.py`, `seal_route*`, the Lambda transport and checks
    460 to 464, 502 to 506, 511 to 514, 517, 520, 521, 525 to 528, 530, 660. Same commit: ROUTE-S-A,
    GATE-ARM-A, ASSET-BUILD-A, IMAGE-A, ASSET-COPY-A, EMBED-ROUTE-A, ARM-L-A, SEALED-RUN-A,
    CONTROLLER-BINDING, NO-WEB-LOCAL-A, PARALLEL-LAMBDA-A, STEP-COST-A, LAUNCH-FLOORS-A rewritten; config
    `launch_ram_floors.json`, `laptop_disk_floor.json`, `cloud_forecast_basis.json`, `tools/cloud_run/`.
    Note: CONTROLLER-BINDING says a change to bound files forces a re-seal of every sealed bundle.
13. WSL legs: rewrite `transport_retry_checks.linux_runner` and `ordinary_final_image_checks.dash_runner` to
    use Git Bash or report the skip; retire `ordinary_final_rehearsal.py` and `compact_ubuntu_disk.ps1`.

**Step 5, references.**
14. RULES_20261201.md evidence table rows, STANDING_ORDERS orders 1, 3, 34, 35, 68, 72, 73, 77, 91, 99, a
    dated retirement note at the top of the loop prompt, README if it ever names them (it does not today),
    the `scaled-build-practice` skill (Lambda example, Google Drive backup line), and the
    `search-before-saying-missing` Drive line once Drive is empty.

### Must be adapted, not cut

- For OneDrive backups: `backup_coverage.py`, `restore_drill.py`, `backup_guarded.py`, `drive_archive.gather`
  (used by `onedrive_archive.py`), `config/drive_no_download.json` manifest folder,
  `config/drive_archive_exclusions.json`, `config/backup_extra_roots.json`, the watchdog backup rule,
  `shimmer-drive-manifests`, BACKUP-NEVER-LAPSE-A and EVIDENCE-BACKUP-A.
- For RunPod: the reaper and session-end salvage (SALVAGE-A), `loop_budget_guard.py` and
  `loop_spend_limits.json`, `step_cost.py`, `launch_floors.py` and its two config files, the light path
  contract (`light_run.py`, QUOTE-CHECKED-A checks 818 to 821, 824), the sealed and bound run contracts
  (sealer, image layers, asset build, gate arm), NO-WEB-LOCAL-A, CLOUD-CONSOLE-A, LIVE-VIEW-A, PROGRESS-A,
  HIDDEN-A (`cloud_run_common.no_window`), the container files (Dockerfile, check 252).

### Things that would break if cut naively

- Deleting `drive_archive.py` breaks `onedrive_archive.py` (imports its `gather`).
- Deleting `instance_reaper.py` breaks `loop_budget_guard.py`, the standing orders check, check 709 and every
  sealed-path module that imports `ledger_view` or `budget_figures`.
- Deleting `launch_floors.py` breaks `resource_reading.py` (ShimmerResourceReading, every 30 minutes).
- Deleting `cloud_run_common.py` breaks 81 tools and the console and review desk checks.
- Deleting `prepare_ordinary_final_run.py` breaks about 20 non-cloud checks.
- Emptying Drive before step 7 makes the coverage task alert every day and the drill fail.
- Disabling the reaper without revoking the Lambda key leaves a valid key with nothing to terminate a machine
  that a stray `launch.py` (watchdog chain rule) could start.

## 9. Not determined

- Whether the five stale `.pyw` one-shot tasks and ShimmerBScore used Lambda (no Lambda markers in the
  scripts; their routes were not traced further).
- The cause of ShimmerDiskSweepDaily's last result 1.
- Which exact gate check runs `ordinary_final_image_checks.dash_runner` (it is in the image-layer group).
- The static check map may miss checks that reach retired code by a path it did not follow; a worktree gate
  run with the retired modules removed is the proof.
- What else is stored in the Google Drive account outside `Shimmer_backups` (not listed, to avoid triggering
  downloads), and whether the OneDrive app syncs `Shimmer-backup` down to the laptop.
- Whether `rclone.conf` holds a Google Drive remote (file not opened by rule).
