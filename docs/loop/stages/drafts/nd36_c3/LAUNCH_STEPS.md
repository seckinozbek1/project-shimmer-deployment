# dev36 C2 rerun: launch steps (3 Dec 2026; D-1326, D-1327; rule 32; rule 27)

Status: prepared before the Fable plan and its fix are known (operator order G-20261203-1811). Nothing in this folder
launches, starts a role or touches the network by itself. Every command below is run by the lead, one per call, from
anywhere (all paths are absolute and in double quotes). No em dashes.

Tooling folder (after the merge into the lead): `"<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3"`,
written `T` below. Main checkout `M` = `"<USER_HOME>\local\shimmer-deployment"`. Light folder
`L2` = `"<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3"` (specs, staged, launches, PLAN.json).

## Parameters (fill once the C2 commit and config exist)

| Name | Value |
|---|---|
| C2 | the full 40-hex hash of the C2 commit, a child of 8b0e1adb4b9f585686afb619b92ca6efcf96e28d |
| BRANCH | the branch holding C2 (for example fix/nd36-c2) |
| VARIANT | the C2 variant config path inside the commit (a path relative to the tree) |
| BLOCK | the block texts file inside the commit (C1: benchmark/baselines/neg_position_block_links.json) |
| CFG_FILE_SHA, CFG_SHA | from step 2 (the variant's file SHA-256 and config digest) |
| OLD_CFG | C1's config digest 4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c |
| P26 | b90b9ba31d3bae48df789fa78d394f39888f1801015add56210737501022dbe5 (the 26-item digest, C1's hand-back) |
| D_LAUNCH | the decision id recording the launch (D-NNNN) |
| ADDENDUM | the C2 addendum file (its SHA-256 is in DECISIONS before the first launch, as for C1) |
| NEW_TOKENS, METHOD, STRATEGY | only when the C2 variant changes them (defaults 6144, reason_first, on); then every command of steps 3, 6 and 7 that has the flag names it |

## What differs from C1, and the numbers behind the sizes

C1 launched `nd36c_*` tooling for 9 light items on 3 machines. C2 generalises it: the number of machines and the piece
sizes come from `nd36c3_plan.py`, the commit, config path and digest are parameters, and a rule 32 smoke step comes first.

C1 measured (output\light_runs\ND36C, light_run_summary.json timing): remote seconds 3476.3, 4545.3, 2696.0 for 9, 9
and 8 prompts; whole machine 3957.1, 4880.9, 3108.7 seconds (66, 81 and 52 minutes). The brief said 45 to 58 minutes of
remote time; the measured range is 45 to 76 minutes (m2 ran 75.8 minutes of remote time and 81 minutes in all). Seconds
a prompt (remote minus 345 s base minus 60 s an item, over the prompts): 328, 447 and 271. The plan uses the slowest
(447) with a margin of 1.25, rounded up to 560 s a prompt (the design figure) and 1.3 times that, 728 s, for the
hold, run and item limits and the backstop. The fixed time outside the remote run is at most 481 s (activation, upload,
download, terminate).

Sizing table (5 machines, the causal validation holds one slot for 40 minutes, spend 733, ceiling 755; minutes):

| Machine | Starts | Prompts (light items) | Wall, design | Wall at 728 s | Hold | Cap USD | Run | Item | Reaper end |
|---|---|---|---|---|---|---|---|---|---|
| m1 | wave 1, 0 | 6 (3+3) | 71.8 | 88.6 | 51 | 2.137 | 49 | 38 | 89.5 |
| m2 | wave 1, 0 | 6 (3+3) | 71.8 | 88.6 | 51 | 2.137 | 49 | 38 | 89.5 |
| m3 | wave 1, 0 | 6 (3+3) | 71.8 | 88.6 | 51 | 2.137 | 49 | 38 | 89.5 |
| m4 | wave 2, +60 s | 6 (3+3) | 71.8 | 88.6 | 51 | 2.137 | 49 | 38 | 89.5 |
| m5 | late, +40 min (causal slot free) | 2 (2) | 33.4 | 39.0 | 26 | 1.089 | 11 | 26 | 40.7 |
| smoke | before the wave | 2 (2) | 33.4 | 39.0 | 26 | 1.089 | 11 | 26 | 40.7 |

Light item sizes (in order c01 to c09): 3,3,3,3,3,3,3,3,2. Last finish: 73.4 minutes after the first launch by design,
89.6 at 728 s a prompt; backstop 95 minutes after the first launch. With no causal hold (all 5 free) the plan is
6,5,5,5,5 prompts and the ceiling finish 77.4; with 4 machines 7,7,6,6 and 101.7. Run `nd36c3_plan.py` again with the
real free slots (step 1): the numbers above are only this layout.

Cap arithmetic (printed by the plan, never typed in): room = ceiling 755 - spend 733 - live-session reserve 7.6 - the
guard's 1 USD margin = 13.400 USD. Running caps at the peak (5 machines) 9.637 + guard reserves (overrun 4 x 0.2 plus
storage share 0.5) 1.253 = 10.890, which fits. Smoke alone: 1.089 + 0.700 = 1.789, fits. Expected spend 0.718 (smoke) +
6.893 (wave) = 7.61 USD; worst case under the caps and the backstop 0.839 + 8.458 = 9.30 USD; after the worst case the
spend is 742.3 and with the live reserve 749.9, under 755. #333's 2.0 USD, if still unspent, leaves 11.4 of room and the
plan still fits (10.890). If the spend is higher at launch, step 1 recomputes and the specs refuse a plan that does not
fit the room. A machine's cap is hold x 0.0419 (guard IV.3: 1.5 x the 1.3 forecast); it runs until its cap at about
1.95 x hold minutes and the reaper ends it at 1.95 x hold - 10, which is set above the ceiling wall of its own row.

## Steps

### 0. Guard reading and the live limits

D-1327 (5 machines, ceiling 755) must be in `M\config\loop_spend_limits.json` on the lead before any launch; the reading
below prints spend, running caps, the ceiling and the machine limit.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" guard
```

### 1. Plan (sizes, holds, caps, backstop, money)

Read the spend from step 0. Free slots: `--machines` the machines free now plus the causal validation's (5 in all),
`--causal-hold` how many of them the causal validation holds, `--causal-minutes` for how long (the first ~40 minutes). Exit 3 means
the caps do not fit the room: do not go on.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_plan.py" --machines 5 --causal-hold 1 --causal-minutes 40 --spend 733 --ceiling 755 --smoke-prompts 2 --out "<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3\PLAN.json"
```

The printed `sizes` list goes to steps 3 and 6 (SIZES, a comma list).

### 2. The two digests of the C2 variant

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_digests.py" --commit C2 --config VARIANT
```

Prints the file SHA-256 (CFG_FILE_SHA), the config digest (CFG_SHA) and the system_advice allowance (must equal
NEW_TOKENS). Record both in DECISIONS with the addendum's SHA-256 before the first launch.

### 3. Place the role S build (dry run first, then real)

The two expected digests are the SHA-256 of the placed files, read now:

```
certutil -hashfile "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\REQUEST_ROLE_S_ND36C3R_BUILD.md" SHA256
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\place_nd36c3_build.py" --c1 C2 --branch BRANCH --variant VARIANT --block BLOCK --p26-sha256 b90b9ba31d3bae48df789fa78d394f39888f1801015add56210737501022dbe5 --config-file-sha256 CFG_FILE_SHA --config-sha256 CFG_SHA --expect-build-sha256 BUILD_SHA --expect-request-sha256 REQUEST_SHA --sizes SIZES --smoke-items 2 --old-config-sha256 4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c --dry-run
```

The same command without `--dry-run` places `ND36C3R_BUILD` (builder, bundle, request) in
`"<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S"`; the disk rule is footprint plus 1 GiB (D-1298, G-1430). Every
path of every command in the placed request is in double quotes (the C1 R2 fix).

### 4. Role S start file, check, start

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\write_nd36c3_build_start.py" --dry-run
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\write_nd36c3_build_start.py"
```

Add `start_s_nd36c3r_build.cmd` to `"<USER_HOME>\local\shimmer-deployment\docs\loop\private\role_starts\ALLOWED_STARTS.json"`
(the lead edits it). The placed request's commands name the new `ND36C3R_BUILD` path, so `role_settings_S.json` needs the
matching allow rule; the check below prints FAIL with the command when it is missing (the lead adds it, then re-checks).

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\tools\loop\role_start_check.py" "<USER_HOME>\local\shimmer-deployment\docs\loop\private\role_starts\start_s_nd36c3r_build.cmd"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\tools\loop\role_starter.py" start start_s_nd36c3r_build.cmd
```

### 5. Wait for the hand-back (counts and digests only)

`ND36C3_DONE.json` appears last in `"<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36C3"`; a stop writes
`ND36C3_STOP` or `ND36C3_BLOCKED.json` there. Read the hand-back only through the stager.

```
cmd /c if exist "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36C3\ND36C3_DONE.json" (echo done) else (echo not yet)
```

### 6. Stage (hand-back to the light path's staged folder; the plan gives sizes and the smoke item)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_stage.py" --expect-ids-sha256 b90b9ba31d3bae48df789fa78d394f39888f1801015add56210737501022dbe5 --prereg "ADDENDUM" --commit C2 --expect-config-sha256 CFG_SHA --plan "<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3\PLAN.json" --old-config-sha256 4cea2c30ec58f706b80a1ffcc5b6d316da604792b86e39305e8570322651638c
```

Prints counts and digests only: 10 light items (c01 to c09 and s01), the 26-item digest, `staged_digests.json`.

### 7. Specs (one per machine of the plan, the smoke spec, the wave file; pins read from the main checkout)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_specs.py" --commit C2 --decision D_LAUNCH --plan "<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3\PLAN.json" --out-dir "<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3\specs" --config-path VARIANT --config-sha256 CFG_SHA
```

Refuses a plan whose caps do not fit the room. Record the printed spec SHA-256s and the five pin digests in DECISIONS.

### 8. Rule 32 smoke: 1 light item of 2 prompts on 1 machine, then the gate

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" launch --machine smoke --decision D_LAUNCH
```

The smoke takes about 33 minutes (hold 26, cap 1.089 USD). When its controller has exited (the last lines of
`"<USER_HOME>\local\shimmer-deployment\output\light_runs\ND36C3_logs\smoke.log"`; no fetch before it exits), run the
gate over the fetched results folder (the `results` folder of the new `light-*` folder under
`"<USER_HOME>\local\shimmer-deployment\output\light_runs\ND36C3"`):

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_smoke.py" gate --results "<USER_HOME>\local\shimmer-deployment\output\light_runs\ND36C3\SMOKE_LIGHT_FOLDER\results" --commit C2 --records "<USER_HOME>\local\shimmer-deployment\external\s05\NEG_DEV36_C3\launches" --expect-prompts 2
```

It runs tools/loop/smoke_gate.py's own classifier (cherry-picked from d6710cd5) over the saved model replies: empty,
unreadable, cut, missing field, refused, incomplete, each at 0 allowed, with `state` and `proposals` required in every
advice reply; run_results.json must show the smoke item exit 0 with integrity passed. Exit 0 writes `SMOKE_GATE.json`
(PASS, this commit): the launcher refuses every wave machine without it. Exit 1 writes `SMOKE_GATE_FAIL.json` and stops
the launch (counts only; fix, then a new smoke on a new commit). A stop of the smoke machine itself: one infrastructure
fix and a retry inside the cap, as in the addendum.

### 9. The wave: waves of at most 3, 60 s apart, then the late machine

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" wave --decision D_LAUNCH
```

Launches m1 to m3 together (5 s apart), 60 s later m4, writes `WAVE.json` (first launch, backstop time), starts the
detached money backstop and prints its time with the by-hand and scheduled-task commands. Each machine's `state.json`
must show its spec's cap and deadline, else it is terminated at once and recorded refused (exit 3).

When the causal validation frees its slot (about 40 minutes later), after a guard reading:

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" guard
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" launch --machine m5 --decision D_LAUNCH
```

It is refused after the backstop time minus its ceiling wall. If the slot was free from the start, plan again with
`--causal-hold 0` in step 1, before specs: then there is no late machine.

### 10. While it runs

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" check-state --machine m1
```

A machine that never started (its record says `no state.json`, no A10 offered) gets the one relaunch slot, 60 s after
the last request, same items, purpose `nd36c3-r`:

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" relaunch --as m2 --decision D_LAUNCH
```

By hand, a machine still running at the backstop (the detached process does this itself):

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_launch.py" backstop --now
```

Fetch only after a controller exits. Results land in `"<USER_HOME>\local\shimmer-deployment\output\light_runs\ND36C3"`;
scoring, the Fable readers and the report follow the C1 addendum's route (rules 20, 28 to 30), with the C2 label.

## Proof on fixtures and on C1's real commit (no launch, no role start, no network)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\test_nd36c3_plan_smoke.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\test_nd36c3_launch.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\test_nd36c3_build.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\test_nd36c3_stage.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\test_nd36c3_place.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c3\nd36c3_dryrun.py"
```

The last one runs steps 1 to 9 in miniature on C1's commit 8b0e1adb as a stand-in (default `--commit`), with a fake
`light_run.py`: plan, place `--dry-run`, start file, build, stage, specs, a wave before the gate refused, the smoke
machine, the gate over fixture replies, the wave of 3 plus 1, the backstop. On the C1 real results folder the gate
(`nd36c3_smoke.py gate ... --item c07,c08,c09 --expect-prompts 8`, a stand-in run) printed PASS with 14 advice replies and
all counts 0 (66 audit calls hold no saved text and are counted as such).
