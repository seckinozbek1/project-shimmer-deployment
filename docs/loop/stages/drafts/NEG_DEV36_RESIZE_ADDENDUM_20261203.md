# dev36 new Shimmer re-run: re-sizing addendum after d01 (revision 2, 3 Dec 2026 02:51 +0300, after both Opus checks; D-1280)

Prereg: docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_PREREG_20261203.md section 8 (iv): "If (iv) is over 20
minutes, the remaining chunks would risk the 26-minute item limit: nothing else launches until a dated decision
re-sizes them." Decisions: D-1276 (d01 check), D-1273 and G-20261203-0135 (fit everything within 750 with realistic
worst cases; live session last), D-1280 (this re-sizing, after Opus check A (timing) and check B (money), both
APPROVE WITH FIXES; their points are answered below). Revision 1 (02:45, ITEM 40, RUN 46, HOLD 82) is withdrawn.

## 1. What d01 measured (records only; no coverage, stance, label or measure read)

- Machine shimmer-loop-light-1203-012625, gpu_1x_a10, launched 01:25:28; total 2,460 s (41 minutes billed, about 0.88
  USD at 1.29 USD an hour); remote 1,915 s; stages: weights 195 s, env 148 s, run 1,560 s.
- run_results: exit_code 124 (the item reached --item-minutes 26 = 1,560 s), integrity passed.
- The pass's replay_measurement.json: complete true, prompts 4, derived calls 25, 1,505 s, written 0.4 s before the
  timeout. The 55 s between 1,505 and 1,560 is start-up before the measurement clock, not slack after it: the item
  took the full 1,560 s (check A). So about 376 s an item against the 233 s the plan took from attempt 3.
- What the limit cut is the process exit only: result.json exit 0, 29 items, 29 reply records, 8 files in
  position_retries (to be confirmed by role S's check, D-1276 (ii)).

## 2. Re-sizing (D-1280)

Keep the staged chunks d02 to d09 (4 items each; no re-build, no re-stage, the same staged_digests b82f80d0 and
passes 405b1b1e) and change only the time flags. Sizing is from the item's wall time, not from the measurement:

| Flag | Was | Now | Why |
|---|---|---|---|
| --item-minutes | 26 | 50 | 3,000 s = 1.92 x d01's item (1,560 s). Worst case from attempt 3's per-prompt times (heavy tail: prompts of 591, 598 and 636 s; d01's primaries about 1.18 x attempt 3, plus about 520 s of position retries and the 55 s load): a 4-prompt chunk holding two tail prompts takes about 2,405 s, inside 3,000 with about 595 s to spare |
| --run-minutes | 32 | 56 | item + 6, as before |
| --hold-minutes | 60 | 97 | light_run's longest follow is 12 + RUN + (2 x ITEM + 5) + 4 = 12 + 56 + 105 + 4 = 177 minutes; the reaper ends a machine about 1.95 x HOLD - 10 = 179.2 minutes after launch, 2.2 minutes later |

The reaper figure 1.95 x HOLD - 10 holds only when the guard does not cut the cap (check A): a cap cut below
hold x 0.0419 brings the reaper's end forward, inside light_run's follow. Hence the launch record checks in section 4.

The guard's cap per launch is HOLD x 0.0419 = 97 x 0.0419 = 4.064, about 4.06 USD (was 2.514). The guard cap follows
the hold, never billed cost: light_run passes the hold as the forecast to the guard (tools/loop/light_run.py line 692,
`guard_decision(prov, ledger, hold_minutes, rate, instance_type)`), so the cap cannot follow d01's real cost. D-1273's
"caps from d01's real cost" is therefore applied as planning figures (section 3); 750 is held mechanically by the
guard, the watchdog and the reaper.

d01 itself: d01's pass is used as it is if role S's d01 check (D-1276 (ii)) passes. That is recorded in DECISIONS.md
before R as a departure from prereg 8 (i) (remote exit 0 was asked; only the process exit was cut: result.json exit
0, 29 items, 29 reply records, 8 files in position_retries). If the check fails for a reason other than the cut,
nothing launches (prereg 8). d01r (d01's chunk again, the new flags) runs only if the check shows the cut lost data.

## 3. Money (guard reading 02:13: spend 711.07 USD, 0 running)

Realistic per chunk when the item limit holds: overhead 15 minutes a machine on d01's evidence (set-up, weights, env,
download, terminate) plus the 56-minute run window: (15 + 56) / 60 x 1.29 = about 1.53 USD. Cap-bound per chunk: every
machine runs to its reaper cap, 4.06 USD.

| Row | Realistic (item limit holds) | Cap-bound (every machine to its reaper cap) |
|---|---|---|
| dev36 d02 to d09 (8 chunks) | 8 x 1.53 = 12.24 | 8 x 4.06 = 32.51 |
| one relaunch slot | 1.53 | 4.06 |
| storage share (0.99 a day) | about 0.50 | about 0.50 |
| ContraDoc new-document paid run (D-1273) | 7.55 (its cap, not an expected cost) | 7.55 |
| ContraDoc staging and re-seal machine time (D-1238 gate run 1.419) | about 1.50 | about 1.50 |
| causal Shimmer pass (D-1255 (1)) | 5.00 (cap) | 5.00 |
| Total before the live session | 28.32, so 711.07 + 28.32 = 739.39 | 51.12, so 711.07 + 51.12 = 762.19 |
| Left for the live session (750 - 3 USD margin - total) | 7.61 | none (12.19 over 750) |

d01r, if needed, adds 1.53 realistic (live session 6.08) or 4.06 cap-bound.

Plainly, in the cap-bound case: dev36's nine launches and storage alone reach 711.07 + 36.58 + 0.50 = 748.15, so the
ContraDoc run, its staging, the causal pass and the live session would not fit, and neither would d01r (a tenth dev36
launch at 4.06 would pass 750). This would not overspend: the guard counts running caps and refuses or cuts any
launch that would pass 750, so the later steps would be held, not paid. The realistic column is the plan; the
cap-bound column is what the guard guards against.

Rules:
- A guard reading (spend, running machines, running caps) is written before each dev36 wave, before the ContraDoc
  run and before the causal pass. A dev36 launch whose cap the guard would cut below 4.06 USD does not go (it would
  bring the reaper's end inside light_run's follow).
- The launch record checks the machine's state.json: cap_usd at least 4.06 and deadline at least start + 179 minutes;
  otherwise the machine is ended at once and recorded as a refused launch.
- At most 3 dev36 machines at once, 60 s apart, at most 4 loop machines in all (rule 27, D-1232); the ContraDoc run
  launches only while 2 or fewer machines run.
- Scope: Lambda spend only. As config/loop_spend_limits.json "counted" states, the guard counts Lambda spend from the
  reaper's ledger reading plus running caps, storage forecast, overrun reserve and the launch's forecast; "the API
  spend has its own ceiling in the spend store (D-S121) and is not counted here".
- Launches: at most 10 after d01 (d02 to d09, d01r if needed, one relaunch for a machine that never started). Counting
  d01's launch the total can reach 11; if it does, this line replaces prereg 9 line 263 ("at most 10 launches").

## 4. Launch order and read time

Before the first launch: role S's d01 check (D-1276 (ii)) and its decision line; the specs regenerated by
nd36_specs.py with the new flags into external/s05/NEG_DEV36_NEWSHIMMER/specs_r2 (the old specs folder is superseded;
specs pin light_run a7c40f85, checked against the file). Waves: d02 to d04 (60 s apart), then d05 to d07, then d08,
d09 (and d01r if needed) as slots free; the relaunch slot last, used once.

Read time: R = L + 5 + RUN + (2 x ITEM + 5) + 10 + 1 = L + 5 + 56 + 105 + 11 = L + 177 minutes, L the last chunk's
planned launch, written as a clock time in DECISIONS.md before the first launch and never moved. A chunk launched
later than planned is read on its own line after R (rule 13). Fetch fallback per machine: only after its controller
has exited, or at its launch + 180 minutes, with `light_run.py fetch --wait-minutes 5`.

Status-table line (rule 14): "dev36 new Shimmer re-run: runs past twice its 20-minute item target (d01 item 1,560 s,
re-sized to 50 minutes); cause: per-item time 376 s against the planned 233 s; D-1280."

## 5. Lines this addendum replaces

- Prereg section 8 line 249: "+105" becomes "+177" (R = L + 177; 177 = 5 + 56 + 105 + 10 + 1).
- Prereg section 9 lines 260 to 267 (hold 60, run 32, item 26, cap 2.514, worst case 25.14 and 735): replaced by
  sections 2 and 3 here (hold 97, run 56, item 50, cap 4.06; money as in section 3).
- Launch steps file lines 125 to 127 (launch count and worst case), line 169 (the d01 flags; the remaining launches
  use the specs_r2 argv with --hold-minutes 97 --run-minutes 56 --item-minutes 50) and line 190 (fetch at launch + 95
  becomes: after the controller exits, or at launch + 180 with --wait-minutes 5). Also superseded with them: lines
  128 and 129 (R = L + 105, fetch + 95) and line 192 (--wait-minutes 15 becomes 5).

## 6. What does not change

The prompts, config 2d6762e4, TIP 814ce7f8, the scorer nd36_score.py 1aa65bf8 and every bar; no coverage, stance or
measure is read before R; version label "the new Shimmer (814ce7f8)"; nothing compared across versions (D-1243).

## 7. Dated note, 2026-12-03 11:57 +0300 (D-1294, before any result): the read time moved earlier

Written before any dev36 outcome, label, stance or measure is seen by anyone: role S has scored nothing of this re-run
(its d01 check returned counts only, D-1288), and the lead holds only
each chunk's remote exit, B1 exit, integrity flag and seconds (DECISIONS Result lines of 3 Dec). The operator asked
(G-20261203-1156, Seckin 11:54) why the read waits until 18:06 when every chunk has already ended.

All nine chunks have run: d02 to d09 ended between about 09:59 and 11:35 with remote_exit 0, B1 exit 0 and integrity passed;
d01 stands on its own D-1288 decision line (item limit at 26 minutes, its records checked by role S). No chunk is
running and no chunk is planned. The rule "written before the first launch and never moved" (section 4) exists so the
read cannot be chosen after a result is seen; moving it earlier now, before any result and with every chunk ended,
keeps that protection, and no chunk can be added or dropped by the move.

New read time: R' = 12:45 +0300 on 3 Dec 2026, fixed, replacing R = 18:06 (section 4, D-1288 Launch line). At R' the
lead places role S's scoring request (prereg section 6); nothing of the re-run is read before R'. If the scoring
request cannot be placed at R' (a refused check, a role slot), it is placed at the first moment after R' that it can
be, and the line says so; R' itself is not moved again. Chunks: all nine are on the read-time line (rule 13 has no
late chunk to apply to: its clause "the read target time stays" protects items still running at the read, and none
is running, so moving the read earlier does not breach it); d01 is read as its D-1288 line and section 2 say.

This is the first time a read time is moved earlier in this loop and a one-time exception. It differs from the ContraDoc
case of 3 Dec (both machines ended early, the read kept at 12:12 with no early-read clause) by the operator's own
relayed instruction (G-20261203-1156); it sets no rule for later reads.

Replaces, for this one move only: section 4's "never moved", prereg section 8's "never moved" (the read-time bullet),
and "R = 18:06" in the D-1288 Launch line and every later DECISIONS line that repeats it (D-1291 and the dev36 Result
lines). Nothing else in
the prereg, this addendum, the bar (prereg section 7) or the scoring changes.
