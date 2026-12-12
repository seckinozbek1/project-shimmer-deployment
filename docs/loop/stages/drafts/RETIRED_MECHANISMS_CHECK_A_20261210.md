# Retired mechanisms plan: independent check A, 10 December 2026

Checked: docs/loop/stages/drafts/RETIRED_MECHANISMS_INVENTORY_20261210.md against the code and the machine.
Read-only. Sources: `schtasks /query /fo csv /v`, both `.claude` settings files and every hook script they name,
Grep over tools/, tools/loop/, scripts/, config/, docs/loop/private (top-level scripts and role_starts),
prompts/, the user skills folder, a static AST map of `scripts/verify_session1.py` CHECKS (638 entries, imports
followed two levels; the gate was not run), and counts from `backup_log.jsonl`, `mechanism_trace.jsonl` and
`reaper_status.json` (fields and counts only). No credential, key or rclone.conf content was opened.
Not checked: the role folders under <USER_HOME>\local\shimmer-roles (command_guard refuses reads there).

## What the plan gets right (confirmed)

- The scheduled task list, states and actions match `schtasks` exactly (29 Shimmer tasks).
- ShimmerDriveBackup is enabled and wrote Drive today (trace `drive_paced cloud_confirmed` 10 Dec 06:01).
- No scheduled task runs `onedrive_archive.py`; `backup_log.jsonl` holds 1 `onedrive_archive` line against 625
  `drive_archive` lines; backup_coverage counts only DRIVE_TOOLS (`backup_coverage.py:92`, `:204` G: path).
- The reaper still lists through the Lambda API with no error (`reaper_status.json`: listed 0, error None, last
  run 10 Dec 10:51 UTC); `reap()` calls `provider.request('instances')` (`instance_reaper.py:906`), so the key
  still answers.
- The watchdog's launch-chain start rule exists (`mechanism_watchdog.py:175-210`, `chain_check` at `:257`).
- No hook in either settings file calls Lambda or Drive tooling.
- `onedrive_archive.py` imports `drive_archive` and `backup_coverage` (`:87-88`); `resource_reading.py` imports
  `launch_floors` (`:28`, `:128`).

## Findings

1. **onedrive_archive needs much more of drive_archive than `gather`.**
   Evidence: `onedrive_archive.py` uses `da.strict_patterns`, `da.gather` (`:530-531`), `da.part_root` (`:590`),
   `da.HashReader` (`:689`), `da.left_counts` (`:881`, `:894`), `da.Refused` (`:982`); and from backup_coverage
   `walk`, `DECLARED_PARTS`, `ROOTS`, `LOOSE`, `SPLIT`, `SKIP_DIRS`, `REGENERABLE`, `irreplaceable`, `drive_only`,
   `archive_exclusions`, `archive_excluded`, `excluded_name`, `credential_name`, `is_link`, `read_log`,
   `parse_time`, `default_paths` (`:927`), `manifest_dir`, `no_window`.
   Severity: must change in the same commit (step 7).
   Fix: the neutral module must carry all six drive_archive names, not only `gather` and the leave-out rules;
   list the backup_coverage names the OneDrive tool relies on and keep them stable when the Drive branch is cut.

2. **The live OneDrive archiver is mostly uncommitted.**
   Evidence: `git diff --stat`: `tools/loop/onedrive_archive.py` +458/-42 lines and `onedrive_archive_checks.py`
   +400 lines since commit 0d0284b0. The gate has no check for it (only one docstring mention, check 849).
   Severity: blocks the cut (step 1.4 and step 7 build on it).
   Fix: add step 0: commit the working copy (key scan included) with its own gate check, so worktree cut
   commits do not start from the older file and the daily task runs reviewed code.

3. **`drive_only` is a privacy guard, not only a Drive flag.**
   Evidence: `backup_records.py:136-150` refuses a records snapshot that carries any drive-only file ("never to
   git"); `backup_coverage.py:711` counts `drive_only_in_git`; `public()` (`:814-826`) and `render()` hide
   drive-only paths; `backup_guarded.py:105-119` reports drive-only faults by count only; `onedrive_archive.py`
   hides paths of a drive-only part in its key_scan. ShimmerRecordsBackup (every 3 h) runs this every time.
   Severity: must change in the same commit (step 7).
   Fix: rename it (for example `off_git`) in config, backup_coverage, backup_records, backup_guarded,
   onedrive_archive and check 470 in one commit. Keep the refusal and the hiding of paths exactly as they are,
   and add a proof that a role-folder file is still refused by the records backup after the rename.

4. **The cut order leaves a gap with no daily off-laptop archive (step 1.1 before step 7).**
   Evidence: step 1.1 disables ShimmerDriveBackup. The OneDrive task is only registered in step 1.4, and the
   "see 7.2" it points to does not exist in the inventory (section 7 has no 7.2). Coverage counts OneDrive only
   after step 7. ShimmerBackupCoverage already ends in faults (`backup_coverage faults` x38, last 10 Dec 06:10).
   Severity: blocks the cut as ordered (BACKUP-NEVER-LAPSE-A, EVIDENCE-BACKUP-A).
   Fix: order it as finding 2, then register ShimmerOneDriveBackup and see one verified full `--all` pass, then
   step 7 with coverage showing COVERED from OneDrive lines. Disable ShimmerDriveBackup only after that. A Drive
   write does no harm meanwhile.

5. **Step 10 turns kept gate checks red.**
   Evidence: check 465 (kept until step 12) runs `tools/loop/spend_limits_checks.py`, which does `import fs_listing`
   at module level (`:21`). Check 530 (dropped only in step 12) runs `launch_floors_checks.py`, which imports
   `launch_chain` and `launch_chain_checks` at module level (`:38-39`). Check 517 (dropped in step 12) runs
   `launch_chain_checks`. Check 698 imports `launch_chain` (`neg_reading_checks.py:343`; the plan names this one).
   Severity: blocks the cut (the gate must stay green at every commit).
   Fix: in step 10, either drop or rewrite 465's fs_listing proof, 517 and 530, or keep fs_listing and
   launch_chain until step 12. Also correct the inventory: seal_route_driver names fs_listing only in a
   docstring (`seal_route_driver.py:348`) and does not import it.

6. **The sealer hashes every CONTROL_FILES path, and that list names files the plan retires.**
   Evidence: `prepare_ordinary_final_run.py:208-229` lists cloud_run_watchdog, cloud_run_common,
   lambda_experiment_provider, instance_reaper, loop_budget_guard, standing_orders_check, seal_route,
   asset_build, run_remote_experiment and others. `:1376` hashes them with `{n: sha(ROOT/n) for n in
   CONTROL_FILES}`, and so do `seal_route.py:819` and `asset_build.py:390`. `seal_job_files` imports
   instance_reaper (`:243`, `:251`). Assertions on the list: `ordinary_final_controller_checks.py:1072-1075`,
   `seal_route_checks.py:1565`, `:2176-2181`, `asset_build_checks.py:468-489`, `ordinary_final_live.py:352-355`.
   Severity: must change in the same commit (steps 11 and 12). If a listed file is deleted, the sealer fails, and
   with it the checks the plan keeps as "indirect only" (262, 274, 277, 280, 286, 287, 311, 321, 325, 546, 689,
   800 to 804).
   Fix: edit CONTROL_FILES and its assertions in the commit that removes or splits each file. State in step 11 as
   well as step 12 that a CONTROLLER-BINDING re-seal follows, because instance_reaper and standing_orders_check
   are bound files.

7. **The live hourly branch backup depends on session_end_salvage.**
   Evidence: `backup_private.py:790-791` imports `session_end_salvage` for `main_root` and `checked_root`, and
   session_end_salvage imports `instance_reaper` at module level (`:66`). ShimmerBranchBackup (hourly, BACKUP-A)
   runs it, and check 386 covers it.
   Severity: must change in the same commit (step 11).
   Fix: move `main_root` and `checked_root` to `shared_paths.py` (or keep them in the neutral core) before
   session_end_salvage or the reaper is split. Name backup_private as a live user in the inventory.

8. **standing_orders_check is not only orders 3 and 35.**
   Evidence: order 2 `check_api_key` (`standing_orders_check.py:469`, `:988`) is the live Claude API spend guard.
   Check 770 (D-1011, NEG-SYNTH-A) proves it through `neg_synth_gen_checks.py:2717`, and `neg_synth_api.py:11,40`
   relies on it. Orders 1 (image, `check_image`) and 85 (instance seal) also read Lambda launch records.
   `loop_budget_guard` refuses every launch on orders 1 to 3 (`:338`, `:396-413`). `session_start.py:78-86`
   (SessionStart hook) prints its staleness at every session.
   Severity: must change in the same commit (step 11).
   Fix: keep order 2 and check 770 untouched; adapt orders 1, 3, 35 and 85 together; list all of them in step 11.

9. **More instance_reaper users than the inventory names.**
   Evidence: `scripts/console_cloud.py:52` imports instance_reaper at module level (`private_ledger`, `read_ledger`,
   `budget_figures`, `warning_figure`, `:182-204`) and is loaded by `scripts/server.py:3482` for the /cloud routes
   (checks 338, 339). `tools/loop/panel_status.py:194`, `:306` reads `reaper_status.json` for the panel spend bar
   (check 680, `config/panel_status.json:16`). `loop_budget_guard.py` uses PREFIX, MARGIN_USD,
   REAPER_PERIOD_SECONDS, ledger_view, budget_figures and BUDGET_EVENTS.
   Severity: must change in the same commit (step 11).
   Fix: keep that ledger API in the neutral core under the same names, or update console_cloud, panel_status and
   the guard in the split commit.

10. **More task registrars and a resume path can bring retired tasks back.**
    Evidence: `tools/loop/register_session_hook.py:38,118` creates ShimmerLoopSessionEnd, and
    `register_checker_tasks.ps1:28-36` creates the checker tasks. `config/graceful_stop.json` lists
    ShimmerLaunchChain, ShimmerUntScitabPrepare, ShimmerUntContradocPrepare, ShimmerDevpStart and
    ShimmerNscoreStart under "stop". `docs/loop/private/GRACEFUL_STOP.json` is in status "stopped" with those five
    recorded, so `graceful_stop.py --resume` would re-enable ShimmerLaunchChain. The `keep` list names
    ShimmerLoopReaper, ShimmerChainBoard, ShimmerFreezeTag and the one-shots.
    Severity: must change in the same commit (step 1.3 and 1.4).
    Fix: in the trigger commit, also edit config/graceful_stop.json and mark GRACEFUL_STOP.json resolved (or
    delete the tasks, so `--resume` finds nothing). Name register_session_hook.py and register_checker_tasks.ps1
    in the registrar step. graceful_checks.py imports chain_board (`:33`); it is not in the gate, but it moves with
    chain_board.

11. **Missed trigger: allow-listed role start files that launch the Lambda light path.**
    Evidence: `docs/loop/private/role_starts/ALLOWED_STARTS.json` admits 410 start names through
    `tools/loop/role_starter.py:43`. Of those, start_al1_b1j1_launch.cmd, start_cd_fresh_n20.cmd,
    start_cd_fresh_n40.cmd, start_demo241.cmd and start_gate_phaseb_g1.cmd run `tools/loop/light_run.py`
    (`suite_launch.py` too in the last one), which imports `lambda_experiment_provider` (`light_run.py:576`).
    The key still answers, so such a start could rent a machine.
    Severity: must change in the same commit (step 1).
    Fix: take the Lambda-reaching names off ALLOWED_STARTS.json in the trigger commit (keep the files as
    evidence), and add role_starts to the inventory.

12. **Missed trigger: the console's cloud mode launches on Lambda.**
    Evidence: `scripts/server.py:3474-3590` (`/cloud`, `/cloud/plans/{id}/launch`) goes through
    `scripts/console_cloud.py`, which runs `console_cloud_inventory.py` and the sealed Lambda path. It is gated by
    the token, the cap and a one-time code, and nothing refuses it today.
    Severity: minor once the key is revoked; must change in step 1 if the key stays valid.
    Fix: revoke the key first (operator), or make cloud mode answer "no rented provider active" until the RunPod
    path exists. Add CLOUD-CONSOLE-A to the trigger step, not only step 12.

13. **No reaper between step 1.2 and the RunPod reaper.**
    Evidence: RULES_20261201.md rule 24 says a stop reaches the reaper and every rented machine is confirmed at
    zero from the provider list. The plan disables the reaper in step 1, but its neutral core plus RunPod plug-in
    come in step 11, "after RunPod tools exist". `loop_spend_limits.json` counts "Lambda spend only".
    Severity: must change in the same commit (the first RunPod launch tool).
    Fix: make the first RunPod launch tool refuse while no provider reaper task is registered and fresh (adapted
    order 35), and add RunPod spend to the counted spend before that first launch.

14. **There is a third WSL leg.**
    Evidence: `ordinary_final_controller_checks.py:4522-4537` `linux_shell()` runs
    `wsl.exe -d Ubuntu -e bash -c` (used at `:1310`, `:1361`, gate check 292). It skips when there is no shell.
    While Ubuntu stays registered without its vhdx, each probe can wait up to its 60 s timeout.
    Severity: minor.
    Fix: add it to step 13, and run `wsl --unregister` (operator) before step 13 so the probes fail fast.

15. **The watchdog runs launch-folder code every 15 minutes.**
    Evidence: `launch_chain.waiting` calls `plan()`, which runs `launch.py status` in each of the 48 chain folders
    (`launch_chain.py:394`, `:928-966`). For ASSET_OLMO2 the status branch is local only (`launch.py:196-200`).
    The latest watchdog trace shows `launch_chain` overdue with `late 0`.
    Severity: minor (no provider call seen in the sampled folder).
    Fix: step 6 removes the whole chain_check call, not only its start rule.

16. **Small corrections.**
    Severity: minor.
    - The reaper's own hard stop reads 10000 USD (`reaper_status.json` hard_stop_usd, budget 10001). Spend
      783.95 USD matches the inventory.
    - Auto-memory notes under `<USER_HOME>\.claude\projects\c--Users-user-local-shimmer-deployment\memory`
      (light-run transport stop, route launch prereqs, paid stop) name Lambda and belong in step 14.
    - `docs/loop/private/PLANNED_STEPS.jsonl` Lambda steps keep promise_watch alerting (trace `promise_watch
      alert` x852). Close them in step 6.
    - The role folders' own Claude settings were not readable here. A lead-side check that they start nothing on
      Lambda is still open.

## Verdict

PLAN OK WITH CHANGES. Add a commit-and-gate step for onedrive_archive first; run OneDrive daily and count it in
coverage before Drive stops; move fs_listing and launch_chain to step 12 or rewrite checks 465, 517 and 530;
handle CONTROL_FILES, backup_private, standing order 2 and console_cloud in the reaper and Lambda commits; and add
role_starts, graceful_stop and the two other registrars to the trigger step.
