# Retired mechanisms: the cut plan, in order (10 December 2026)

Sources: the inventory (RETIRED_MECHANISMS_INVENTORY_20261210.md) and two independent Opus high checks, A from the
list (RETIRED_MECHANISMS_CHECK_A_20261210.md) and B from the triggers outward (RETIRED_MECHANISMS_CHECK_B_20261210.md).
Both verdicts: PLAN OK WITH CHANGES. This plan takes in every change they asked for. Nothing below has been done; each
stage starts on Seckin's yes. Deletions go through tools/loop/safe_delete.py with a DELETE_APPROVALS line.

## Stage 0: make the live replacements first (nothing is cut)

0.1 OneDrive backup tool: commit it with the three review proofs and the four run guards it lacks (run lock, trace
    line, ALERT line, RAM and disk wait, as drive_paced.py has), add a gate check that executes it, fresh review.
0.2 Coverage and the restore drill count OneDrive (they read a Drive path today).
0.3 One verified full OneDrive pass (--all, 368 parts, about 219 GB), then a daily OneDrive task.
0.4 Move the Anthropic API spend warning out of the Lambda reaper into a live task (resource reading or watchdog).
0.5 Move the main-checkout lookup that backup_private.py takes from session_end_salvage (which imports the reaper)
    into shared_paths.py, so the hourly and 3-hourly git backups no longer depend on the reaper.
0.6 Move the six things onedrive_archive.py imports from drive_archive.py into a neutral module; keep the drive_only
    refusal (role folders and negotiation sets never go to git) under a neutral name.

## Stage 1: triggers (disable, nothing deleted)

[Note 10 Dec 2026, D-1433: Seckin 16:47: the Lambda API key is NOT revoked; it stays unused and is never printed. The
revoke step in 1.4 and in every later line is void; the rest stands. Steps that do not wait for the OneDrive full run
now run in parallel.]

1.1 Remove the watchdog rule that starts launch_chain.py by itself, and its 15-minute `launch.py status` sweep of 48
    Lambda launch folders; make `graceful_stop.py --resume` no longer re-enable ShimmerLaunchChain.
1.2 Disable ShimmerDriveBackup (only after 0.3): from then on backups go to OneDrive only.
1.3 Remove the 5 allow-listed role start files that launch the Lambda light path; turn off the console's cloud mode
    route to Lambda.
1.4 Disable the Lambda reaper task, then Seckin revokes the Lambda API key in the Lambda console.
1.5 Update the task-setup scripts so they no longer recreate removed tasks (register_mechanism_tasks.ps1,
    register_session_hook.py, register_checker_tasks.ps1, config/graceful_stop.json, graceful_checks.py).
1.6 Google Drive for desktop: stop it and remove its start-up entry (G: and its 6.6 GB cache go with it; uninstall on
    Seckin's word). WSL: unregister the Ubuntu entry whose disk is gone; Docker Desktop: uninstall on his word.
1.7 Six stale one-shot tasks whose route could not be proven (five .pyw tasks and ShimmerBScore): Seckin's call;
    proposal: disable.

## Stage 2: code (one commit per mechanism, gate green at each)

2.1 Lambda-only tools (about 60 files) go to scripts/archived or are deleted, each with the gate checks that execute
    them retired in the same commit (about 30). Kept checks that import a removed module are fixed first (check 465
    imports fs_listing; 517 and 530 import launch_chain).
2.2 The sealer's CONTROL_FILES list names the Lambda adapter, the reaper and the standing-orders check: edit the list
    and its tests in the same commit, then re-seal (about 20 kept checks depend on it: 262, 274, 800 to 804).
2.3 The reaper's other live users are adapted, not broken: the budget guard, console_cloud.py (/cloud routes),
    panel_status.py (spend bar), the standing-orders check (orders 1, 2, 3, 35 and 85; order 2 is the live Claude API
    spend guard, check 770).
2.4 Drive-only tools (6 files) and their 13 gate checks (430 to 432, 470, 471, 575 to 578, 640 to 643), after 0.6.
2.5 Laptop WSL and Docker tools (6 files); the three WSL legs in the image checks (including check 292).
2.6 Kept on purpose: cloud_run_common.py (81 users), the sealer, launch_floors.py (keys renamed provider-neutral),
    and the rules that still apply on RunPod (light path, salvage, spend, console cloud mode), adapted provider-neutral.

## Stage 3: config, rules, docs

3.1 Config: 13 files; the 4 shared with live code are renamed or trimmed, not deleted.
3.2 Rules: about 25 blocks in CLAUDE.md and docs/CLAUDE_REFERENCE.md, about 14 standing orders, the loop prompt,
    RULES rule 17 and its table rows: retired or rewritten provider-neutral. RULES rule 17 forbids deleting Drive,
    so it needs Seckin's amendment before Drive is emptied.
3.3 The scaled-build-practice skill and the memory notes that name Lambda or Google Drive.

## Stage 4: before the first RunPod launch

4.1 A RunPod reaper task registered and fresh; the first RunPod launch tool refuses until it is (rule 24).
4.2 Lambda spend record: the reaper reports 783.94 USD, above the 750 USD figure in CLAUDE.md, which RULES says was
    lifted on 9 December: reconcile the record.

## Not checked

The role folders under shimmer-roles (the command guard blocks the lead's reads), whether they start anything on
Lambda; why ShimmerDiskSweepDaily last exited with 1; what else is in the Google Drive account.
