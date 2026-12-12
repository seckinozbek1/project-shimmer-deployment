# Retired mechanisms, independent check B (10 December 2026)

Read-only. Built from the triggers outward first (schtasks, the two project settings files, the global settings
files, the gate parsed statically with `ast`; the gate was not run), then compared with
`RETIRED_MECHANISMS_INVENTORY_20261210.md`. Nothing was changed, no network call was made, no credential file
was opened.

## 1. Trigger-to-code map

Legend: L = reaches Lambda (API, ssh, launch, ledger), D = reaches Google Drive (G:, drive_archive, DriveFS),
W = laptop WSL or Docker, - = none. "Live" = enabled or fires on every session.

| Trigger | State | Entry | Level 1 and 2 (imports, subprocess) | Reaches |
|---|---|---|---|---|
| ShimmerLoopReaper (5 min, anaconda pythonw) | live | tools/loop/instance_reaper.py | `real_provider` -> `agent_wrapper.resolve_config_path` + `cloud_run_watchdog.LambdaTermination` (instance_reaper.py:1019-1027); `cloud_reference_spend` for the **API spend warning** (1064-1083, 1218-1224) | L (call succeeds: last status listed 0, error null) |
| ShimmerLoopSessionEnd (sign-out event) | live | tools/loop/session_end_salvage.py | top-level `import instance_reaper` (:66), `cloud_run_common.no_window` (:67) | L |
| ShimmerMechanismWatchdog (15 min) | live | tools/loop/mechanism_watchdog.py | `launch_chain.waiting` runs `launch.py status` per chain folder (launch_chain.py:947-966, 362-364); when late, **Popen of launch_chain.py** (mechanism_watchdog.py:175-209); reads reaper_status.json; expects `drive_paced cloud_confirmed` (:154); sync_watch, handback_watch, promise_watch | L (can start a launch), D (expectation only) |
| ShimmerDriveBackup (daily 03:30) | live, wrote G: today 06:01 | tools/loop/drive_paced.py | `drive_archive`, `backup_coverage`, DriveFS SQLite | D |
| ShimmerBackupCoverage (daily 05:00) | live | backup_guarded.py coverage -> backup_coverage.py | `G:/My Drive/Shimmer_backups` default (:204), `DRIVE_TOOLS` (:92), `drive_stat` | D |
| ShimmerRestoreDrill (daily 05:30) | live | backup_guarded.py drill -> restore_drill.py | `cov.drive_archives`, `restore_drive` | D |
| ShimmerBranchBackup (hourly) | live | backup_guarded.py branches -> backup_private.py | `cloud_run_common.no_window` (:48); **`import session_end_salvage` for the root (:790-791) -> `import instance_reaper`** | L by import (no call) |
| ShimmerRecordsBackup (3 h) | live | backup_guarded.py records -> backup_records.py | imports `backup_coverage` and `backup_private` (same chain to instance_reaper) | D and L by import (no call) |
| ShimmerResourceReading (30 min) | live | resource_reading.py | `launch_floors` | L config by import |
| ShimmerLoopRecovery (10 min) | live | checker_tasks.py recovery | heartbeats only; alert text names the reaper (:273, :279) | text only |
| ShimmerDiskSweepDaily (daily) | live | checker_tasks.py disksweep -> disk_sweep.py --dry-run | config/disk_sweep.json has no Lambda or Drive kinds | - |
| ShimmerLaunchChain, ChainBoard, FreezeTag, DevCdAfter, NuntAfter, UntContradoc*, UntScitab*, DevpStart, NscoreStart, Ncloud*, Ncmpb*, BScore, PanelFreshness, Compliance, Followthrough, CheckerCheck | disabled | launch_chain.py, chain_board.py, external/s05 launch.py and .pyw | Lambda launch folders | L (dormant) |
| PreToolUse hooks (project settings.json) | live | command_guard.py, remote_trigger_allow.py, panel_write_allow.py | command_guard imports `cloud_run_common.no_window` with a fallback (:125-133) | - (shared helper) |
| SessionStart, PreCompact, PostToolUse, Stop, UserPromptSubmit, statusLine (settings.local.json) | live | session_start.py, precompact.py, inbox_hook.py, progress_request_hook.py, stop_guard_hook.py -> continue_hook.py, statusline.py | stdlib only | - |
| Global hooks (<USER_HOME>\.claude\settings.json) | live | `.orca/agent-hooks/claude-hook.cmd` | not Shimmer | - |
| OneDrive backup (onedrive_archive.py) | **no trigger** | by hand | imports `drive_archive` (:88) and `backup_coverage` (:87); no lock, no trace, no ALERT line; 755 lines uncommitted (`git diff --stat`) | D by import |

Registrars that recreate these tasks: `register_mechanism_tasks.ps1` (Drive, LaunchChain, Coverage, Drill,
Watchdog, Records, Branch, Resource, PanelFreshness), `register_checker_tasks.ps1`, `register_session_hook.py`
(ShimmerLoopSessionEnd), `register_disk_sweep.py`, `register_backup_task.py`. No script registers
ShimmerLoopReaper. `config/graceful_stop.json` names nine of the tasks to be deleted.

Gate (static, 638 CHECKS): Drive code runs in checks 430, 431, 432, 470, 471, 575, 576, 577, 578, 640, 641,
642, 643; reaper or salvage in 348, 709; launch chain or launch.py in 517, 698, 705, 706; fs tools in 395, 661,
465; light_run in 820, 824; Lambda wording or code in 460, 502, 503, 504, 520, 530, 711; cloud_run_common in
292; docker in 252 (Dockerfile ruling). This agrees with the plan's section 4, which is the more complete list
(it also has 350, 849, 797 to 799 that my one-level parse did not reach).

## 2. Differences from the plan

1. **The reaper also carries the Anthropic API spend warning.** `warnings_due` (instance_reaper.py:1064-1083)
   writes the `API` warning from `cloud_reference_spend`, and only after a successful Lambda listing
   (:1218 `if code == 0`). The plan's step 1.2 (disable ShimmerLoopReaper, revoke the key first) silently ends
   the API spend warning; revoking the key alone already does (provider error -> code 1). Plan section 3.3
   calls the reaper Lambda plus ledger only. Severity: blocks the cut. Fix: before disabling the reaper or
   revoking the key, move the API warning to a live task (for example resource_reading or the watchdog, both
   enabled), with its own check; same commit as the reaper trigger change.

2. **The hourly and 3-hourly git backups import the reaper.** backup_private.py:790-791 resolves the main
   root through `session_end_salvage`, which imports `instance_reaper` at module level (:66); backup_records
   imports backup_private. Plan step 11 (reaper split, Lambda plug-in removed) and its "things that would
   break" list do not name this; a rename or move breaks ShimmerBranchBackup and ShimmerRecordsBackup
   (exit 2). Severity: must change in the same commit. Fix: move `main_root`/`checked_root` into
   `shared_paths` (already the root resolver) and point backup_private at it, before or with the reaper split.

3. **The watchdog's launch-chain start is a trigger, but the plan cuts it after the triggers.** Step 1
   disables the reaper; the chain rule removal is step 2.6. Between them a ready chain step would start
   launch.py with no reaper running (and with the key still valid if the operator has not revoked it yet).
   `graceful_stop.json` does not stop the watchdog either. Severity: blocks the cut (order). Fix: remove
   `chain_check` from mechanism_watchdog.py (mechanism_watchdog.py:193-210, 257) in step 1, before the reaper
   task is disabled, and drop the `launch_chain` row from LIMITS (it is already overdue since 4 Dec and keeps
   ALERT.md busy).

4. **The OneDrive tool is not ready to replace ShimmerDriveBackup unattended.** onedrive_archive.py has no
   run lock, no `mc.trace` line, no ALERT.md line, no RAM or disk wait (drive_paced has all four:
   drive_paced.py:217, 276-314), and its current form is uncommitted (397 lines changed). Plan step 1.1 and
   7 say "register a daily ShimmerOneDriveBackup running `onedrive_archive.py --all`". A task over the
   working-copy file would back up from uncommitted code, and the watchdog could not see it. Severity: blocks
   the cut (BACKUP-NEVER-LAPSE-A). Fix: commit the tool with its proofs; add lock, trace (`onedrive_archive`
   result lines) and ALERT on failure (a small pyw wrapper like backup_guarded is enough); point the watchdog's
   `drive_backup` row at it; only then disable ShimmerDriveBackup.

5. **Step 1.1 references "7.2", which does not exist** (section 7 is desktop apps; the OneDrive task is step 7
   of section 8). Severity: minor. Fix: correct the reference and make step 7 a precondition of step 1.1.

6. **Other registrars and task lists.** Plan step 1.4 edits only register_mechanism_tasks.ps1.
   register_session_hook.py recreates ShimmerLoopSessionEnd; register_checker_tasks.ps1 and graceful_stop.json
   (stop: ShimmerLaunchChain, ShimmerUntScitabPrepare, ShimmerUntContradocPrepare, ShimmerDevpStart,
   ShimmerNscoreStart; keep: ShimmerLoopReaper, ShimmerFreezeTag, ... ShimmerChainBoard) and its proof
   tools/loop/graceful_checks.py:37 name deleted tasks. graceful_stop tolerates a missing task (:104-105), so
   nothing breaks, but the lists go stale. Severity: must change in the same commit as the task deletions.

7. **Watchdog alert noise between steps.** Disabling ShimmerDriveBackup and the reaper makes `drive_backup`
   and `reaper` overdue (mechanism_watchdog.py:70, 78), and a revoked key makes `reaper:error` alerts
   (:250-252). The plan notes the reaper part only. Severity: minor if fix 3 and 4 land with step 1. Fix: change
   the LIMITS rows in the same commit as each trigger change.

8. **command_guard depends on cloud_run_common.** It is a PreToolUse hook on every tool call; it has a
   fallback (command_guard.py:128-133), so a split cannot lock sessions out, but the plan's hook section says
   no hook touches the shared cloud module. Severity: minor. Fix: keep `no_window` in place (or a neutral
   module) and leave the fallback.

9. **Reaper interpreter.** ShimmerLoopReaper and ShimmerLoopSessionEnd run under anaconda pythonw, the other
   tasks under `py -3.12`. A neutral reaper core must be proven under the interpreter its task uses.
   Severity: minor.

Points where the plan is right and my map agrees: drive_archive cannot be deleted while onedrive_archive
imports it; backup_coverage must count OneDrive before Drive is emptied; launch_floors stays for
resource_reading; cloud_run_common and the sealer stay; rule 17 must be amended first; the gate groups.

## 3. Cut order

The plan's order (triggers, live adaptations, empty Drive, Lambda code, references) is sound in shape, but
step 1 is not safe as written: items 1 (API warning), 3 (chain start) and 4 (OneDrive not unattended) must be
done before or with the step 1 task changes, and item 2 before step 11.

Verdict: PLAN OK WITH CHANGES
