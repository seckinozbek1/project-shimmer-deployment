# Speed figures from today's records (3 December 2026)

Order G-20261203-1818. Read from summaries, statuses, plans, the reaper ledger and the gate job report only. No machine launched, no provider call, no reply text or key read. Per the operator's clarification (G-1818b) the speed MEASUREMENT is a beta item, done today, and this note holds its figures. Speed-ups stay in v1.0 (#241 speed-up part, #264).

Sources: output/light_runs/<RUN>/light-*/light_run_summary.json (timing), results/status.json (stages), results/run_results.json, plan.json (entry and prompt counts); docs/loop/private/budget_ledger.jsonl termination lines (actual_minutes, actual_cost); external/s05/GATE_FINAL333_20261203/results (job_report.json, run.json). Rate 1.29 USD per hour on every machine (gpu_1x_a10).

## Per run

| Run | Machines | Items / prompts | Wall min (first launch to last termination) | Remote s (sum; longest) | Run-stage s (sum) | Billed min | Cost USD |
|---|---|---|---|---|---|---|---|
| dev36 C1 (ND36C) | 3 | 26 items (P26); plan.json: 9 replay entries, 26 prompts (3 per entry, 2 in c07), 9 of 9 exit 0 | 84.8 | 10717.6; 4545.3 | 9669.6 | 200 (66 + 82 + 52) | 4.300 |
| causal fix1 (CAUSAL_FIX1) | 1 | 120 prompts planned, 110 ran (11 of 12 entries; stopped at the deadline) | 106.6 | 5911.3 | 5567.0 | 107 | 2.3005 |
| causal fields smoke | 1 | 10 prompts (2 entries, both exit 0) | 18.0 | 748.7 | 399.4 | 19 | 0.4085 |
| #333 gate (GATE_FINAL333) | 1 | 636 checks (619 PASS, 9 FAIL, 2 ERROR, 6 SKIP; failing set equals the expected 11) | 62.7 | 3431.8 (environment 338.1, gate 3082.3) | 3082.3 (gate) | 63 | 1.3545 |
| dev36 C2 | TO_FILL_C2 | TO_FILL_C2 | TO_FILL_C2 | TO_FILL_C2 | TO_FILL_C2 | TO_FILL_C2 | TO_FILL_C2 |
| causal small run (2) | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 | TO_FILL_CAUSAL2 |

No dev36 C2 or causal second run folder existed under output/light_runs when this was written, so those slots stay open.

Per machine, dev36 C1: m1 total 3957.1 s, remote 3476.3, run 3127.5, billed 66 min, 1.419 USD; m2 total 4880.9 s, remote 4545.3, run 4195.0, billed 82 min, 1.763 USD; m3 total 3108.7 s, remote 2696.0, run 2347.1, billed 52 min, 1.118 USD.

## Per item and per prompt

| Run | Min per item or prompt | USD per item or prompt | Run-stage s per item or prompt |
|---|---|---|---|
| dev36 C1, per item (26 items = 26 prompts) | 7.69 | 0.165 | 372 |
| causal fix1, per prompt ran (110) | 0.973 | 0.0209 | 50.6 |
| causal fix1, per prompt planned (120) | 0.892 | 0.0192 | n/a |
| causal fields smoke, per prompt (10) | 1.90 | 0.0409 | 39.9 |
| #333 gate, per check (636) | 0.099 | 0.00213 | 4.85 |
| 23 November M0 baseline, per item (6) | 9.17 | 0.197 | 321 (58.6 percent of 3283 billed s, 6 items) |

## Baseline

23 November 2026 speed run M0 (V105_speed_M0): 6 of 6 batch entries exit 0, 55 minutes, ledger 1.1825 USD (1.18), billed 3283 s split workload 58.6 percent, setup 17.9, between entries 10.8, boot 6.7. Cited at docs/loop/DECISIONS.md line 9187; result file external/s05/V105_speed_M0/RESULT_20261123.md.

## Dominant time

- dev36 C1: the model run is dominant. Of the 11946.7 s total across the 3 machines, the run stage is 80.9 percent, weights plus environment (725.2 s + 272.6 s) 8.4, machine activation (656.0 s) 5.5, termination (455.0 s) 3.8. Per machine the fixed cost (boot, weights, environment, terminate) is about 21 to 24 minutes of a 52 to 82 minute bill; the spread between machines (2347 s to 4195 s of run) is uneven entry load, c06 alone ran 2442 s.
- causal fix1: run stage 86.4 percent of 6441.1 s total; weights plus environment 5.2; activation 4.9. Fixed cost is amortised over 110 prompts.
- causal fields smoke: boot and weights dominate. Run 35.5 percent of 1123.8 s; weights plus environment 29.8; activation 20.1; terminate 8.5. A 10 prompt run is mostly start-up.
- #333 gate: gate run 81.5 percent of the 3780 billed seconds; environment 8.9 (weights hash 5.4 s); the rest is boot, upload and terminate.
- 23 November baseline: setup, between-entry and boot together were about 41 percent; the workload was 58.6 percent.

## Plain statement

- Per item today versus then: dev36 C1 costs 7.69 min and 0.165 USD per item against 9.17 min and 0.197 USD per item on 23 November (about 16 percent lower on both). The run seconds per item are in the same range (372 s now, about 321 s then); the saving is a smaller share of boot and setup, not a faster model. The two workloads differ (dev36 replay prompts with system_advice and audit versus the V105 batch entries), so this is an indicator, not a like for like speed measurement.
- Dominant time: the model run, 81 to 86 percent of machine time on the long runs (dev36 C1, causal fix1, gate). Boot and weights dominate only on short runs (the 10 prompt smoke).
- The speed measurement is a beta item and is made today from these records. Speed-ups stay in v1.0 (#241 speed-up part, #264).

## Headline

Today: 7.69 minutes and 0.165 USD per item (dev36 C1, 26 items, 3 machines, 200 billed minutes, 4.30 USD). 23 November: 9.17 minutes and 0.197 USD per item (6 items, 55 minutes, 1.18 USD).

## Per step (seconds; status.json stages and summary timing)

Steps: activation = machine boot to usable (summary), weights, env, run (status.json stages), pack = summary "package" (local packing), terminate (summary).

| Machine | activation | weights | env | run | pack | terminate | remote | total | billed min | USD |
|---|---|---|---|---|---|---|---|---|---|---|
| dev36 C1 m1 | 285.3 | 235.6 | 94.9 | 3127.4 | 4.9 | 150.0 | 3476.3 | 3957.1 | 66 | 1.419 |
| dev36 C1 m2 | 152.4 | 251.9 | 85.7 | 4195.0 | 4.9 | 150.0 | 4545.3 | 4880.9 | 82 | 1.763 |
| dev36 C1 m3 | 218.3 | 237.8 | 92.0 | 2347.1 | 5.1 | 155.0 | 2696.0 | 3108.7 | 52 | 1.118 |
| causal fix1 | 314.1 | 237.1 | 99.7 | 5567.0 | 11.0 | 150.0 | 5911.3 | 6441.1 | 107 | 2.3005 |
| causal fields smoke | 225.4 | 244.7 | 89.7 | 399.4 | 5.5 | 95.0 | 748.7 | 1123.8 | 19 | 0.4085 |
| #333 gate | n/a | environment 338.1 (weights hash 5.4) | in environment | gate 3082.3 | n/a | n/a | 3431.8 | upload 38.3 + remote 3431.8 | 63 | 1.3545 |

Fixed cost per light machine (weights + env) is about 330 s on every run; activation 152 to 314 s.

## Per item seconds (the entry timer) and cost

The only timer is per plan entry (light_remote.py writes it to run_results.json, field seconds). An entry holds 3 prompts on dev36 C1 (2 in c07), 10 on causal fix1, 5 on the smoke. Per prompt seconds below are entry seconds divided by the entry's prompt count (an average, not a measured value). Cost is recorded per machine only (billed by wall time), so cost per item is the run's billed cost divided by its prompts.

| dev36 C1 entry | Machine | Prompts | Entry s | s per prompt (avg) |
|---|---|---|---|---|
| c01 | m1 | 3 | 834.1 | 278.0 |
| c02 | m1 | 3 | 1049.6 | 349.9 |
| c03 | m1 | 3 | 1243.3 | 414.4 |
| c04 | m2 | 3 | 714.0 | 238.0 |
| c05 | m2 | 3 | 1038.4 | 346.1 |
| c06 | m2 | 3 | 2442.2 | 814.1 |
| c07 | m3 | 2 | 349.2 | 174.6 |
| c08 | m3 | 3 | 819.5 | 273.2 |
| c09 | m3 | 3 | 1178.1 | 392.7 |

causal fix1 entries (10 prompts each): cf1_m1a 524.0, m1b 418.0, m1c 400.2, m1d 388.4, m1e 411.3, m1f 615.0, cf1_m2a 487.0, m2b 642.5, m2c 549.7, m2d 439.3, m2e 690.1 s (the 12th entry did not run). Range 38.8 to 69.0 s per prompt.
causal fields smoke entries (5 prompts each): cs3_m1a 171.6 s (34.3 per prompt), cs3_m1b 227.5 s (45.5 per prompt).
#333 gate: one timed gate step, 3082.3 s over 636 checks (4.85 s average).

Cost per item: dev36 C1 0.1654 USD (26); causal fix1 0.0209 USD per prompt ran (110), 0.0192 per planned (120); smoke 0.0408 USD (10); gate 0.00213 USD per check (636); 23 November 0.197 USD (6).

## Where the records lack a per-item timer

- No per-item or per-prompt timer exists in light_run_summary.json, status.json or run_results.json. The finest timer is the plan entry. Per prompt figures here are entry averages. No timer was added to bound code.
- causal fix1 stopped at its deadline: 110 of 120 prompts ran; the 12th entry has no timer row.
- The gate job records one gate step, no per-check timer.
- Billed minutes and cost exist per machine only (ledger termination line).

## Refilling the C2 and causal small run rows

Helper in the scratchpad (not in the repository): <USER_HOME>/AppData/Local/Temp/claude/98615fb4d64ceccf/24c8e1ad-f356-485a-b9b1-6599badd8dfe/scratchpad/speed_table.py

    py -3.12 speed_table.py output/light_runs/<RUN> [more run folders] [--items N]

Run it from the repository root. It reads every light-* folder of a run (light_run_summary.json, results/status.json, results/run_results.json, plan.json) and docs/loop/private/budget_ledger.jsonl termination lines (matched by instance name), and prints per machine the steps, entry seconds, billed minutes and cost, then the run total (machines, wall, billed, USD, remote and run-stage seconds) and per item or per prompt figures (--items N overrides the prompt count). Copy the TOTAL and per-item lines into the TO_FILL_C2 and TO_FILL_CAUSAL2 rows. Billed and cost print None until the run has ended and the ledger has its termination line.
