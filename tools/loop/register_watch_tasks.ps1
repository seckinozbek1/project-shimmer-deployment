# Registers and re-enables the loop's watch tasks of 12 December 2026 (D-1517, D-1518; G-20261212-1300 items 2 and 3):
#   ShimmerAlertPush   every 10 minutes   tools/loop/alert_push.py     ALERT.md to the panel status data, emergency wake
#   ShimmerOrphanWatch daily at 07:30     tools/loop/orphan_watch.py   the mechanical orphan list
# and switches on every task named in "must_run" of config/allowed_disabled_tasks.json that is disabled
# (never one listed under "tasks" there). Idempotent: running it again changes nothing that is already right.
# The tasks run the scripts of the MAIN checkout (SHIMMER_MAIN_CHECKOUT, else the folder above .claude\worktrees,
# else this checkout), so a worktree's copy of this script registers the same task actions as the main one.
# It deletes nothing and writes no file.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\loop\register_watch_tasks.ps1 [-Plan]
param([switch]$Plan)
$ErrorActionPreference = 'Stop'
$here = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if ($env:SHIMMER_MAIN_CHECKOUT) { $root = (Resolve-Path $env:SHIMMER_MAIN_CHECKOUT).Path }
elseif ($here -match '^(.*)\\\.claude\\worktrees\\[^\\]+$') { $root = $Matches[1] }
else { $root = $here }
$pyw = 'C:\WINDOWS\pyw.exe'
$user = "$env:USERDOMAIN\$env:USERNAME"
$cfg = Get-Content -Raw -Encoding UTF8 (Join-Path $here 'config\allowed_disabled_tasks.json') | ConvertFrom-Json
$allowedOff = @($cfg.tasks.PSObject.Properties.Name)

function Register-WatchTask([string]$name, [string]$script, $trigger, [int]$limitMinutes, [string]$text) {
    $old = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if ($old -and -not $old.Settings.Enabled) { "left alone, $name is disabled"; return }
    if ($Plan) { "would register $name ($script)"; return }
    $action = New-ScheduledTaskAction -Execute $pyw -WorkingDirectory $root `
        -Argument "-3.12 -X utf8 `"$root\tools\loop\$script`""
    $settings = New-ScheduledTaskSettingsSet -Hidden -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
        -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes $limitMinutes)
    $p = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $p -Settings $settings `
        -Description $text -Force | Out-Null
    "registered $name"
}

$every10 = New-ScheduledTaskTrigger -Once -At ((Get-Date).Date.AddMinutes(4)) -RepetitionInterval (New-TimeSpan -Minutes 10)
Register-WatchTask 'ShimmerAlertPush' 'alert_push.py' $every10 10 `
    'Shimmer loop: every 10 minutes, ALERT.md lines to the panel status data; wakes only for loop down, money or data loss (no Claude unless it must wake).'
Register-WatchTask 'ShimmerOrphanWatch' 'orphan_watch.py' (New-ScheduledTaskTrigger -Daily -At '07:30') 30 `
    'Shimmer loop: daily mechanical orphan list (what nothing calls, what names something removed, a task of a retired route); ALERT.md when a hard one is new.'

foreach ($name in $cfg.must_run) {
    if ($allowedOff -contains $name) { "not enabled, $name is listed as allowed off"; continue }
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if (-not $t) { "missing, $name is not registered"; continue }
    if ($t.Settings.Enabled) { "already enabled, $name"; continue }
    if ($Plan) { "would enable $name"; continue }
    Enable-ScheduledTask -TaskName $name | Out-Null
    "enabled $name"
}
