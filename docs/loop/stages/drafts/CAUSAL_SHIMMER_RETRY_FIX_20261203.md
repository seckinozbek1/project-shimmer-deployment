# Causal Shimmer pass: the fix and the one retry after the item-limit stop (D-1088 procedure, draft, 3 December 2026 11:12 +0300)

Written by the one Fable of the D-1088 procedure. Nothing staged, placed, launched, spent or committed. No reply,
prompt, key or label was opened; the two run folders under output\light_runs\CAUSAL_SHIMMER were listed by file
name only; role folders by folder name only. Sources: DECISIONS D-1088 (line 10608), D-1289 to D-1292 and the
Result line of 11:09 (lines 11302 to 11317); the prereg `docs/loop/stages/CAUSAL_LOCAL_ARMS_PREREG_20261202.md`
("the prereg"); the addendum `CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md` ("the addendum"); the steps file
`CAUSAL_SHIMMER_PASS_STEPS_20261203.md` sections 4 and 5 ("the steps file"); RULES_20261201.md rules 13, 20, 21, 27;
`tools/loop/light_run.py` (lines 84, 692 to 706, 899, 930 to 974, 1139 to 1141), `tools/loop/light_remote.py`
(lines 335 to 368); `external/s05/CAUSAL_B1/causal_b1_stage.py` (lines 162 to 177, 204 to 267, 315 to 332);
`config/loop_spend_limits.json`.

Paths: M = <USER_HOME>\local\shimmer-deployment; RR = <USER_HOME>\local\shimmer-roles;
OUTS = M\output\light_runs\CAUSAL_SHIMMER; STR = RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER_RETRY\staged (new).

## 0. The cause, counted (unpaid)

- The stop is the light path's own limit, not a model or code fault: `light_remote.stage_run` runs each staged item
  as one process under `timeout=plan['item_timeout_seconds']` (line 355) and writes exit 124 when it passes
  (line 357). `--item-minutes 15` gave 900 s. All six items ended at 900.1 s with no result.json, so integrity is
  not set on any of them.
- Counts (Result line 11:09): 181 reply records of 269, about 30 an item of 45 (44). (5,400 s less six model loads)
  over 181 is about 27 to 30 s a call. The B1 form took 6.4 to 9.9 s a call. The steps file named this as its OPEN
  risk (section 4, the `--item-minutes` row): "fields replies are longer than B1 replies and no light-path
  measurement of the fields form exists".
- So a 45-call item needs about 22 to 23 minutes at the measured rate and up to about 36 minutes at 45 s a call.
  Nothing else failed: both machines remote_exit 0, pin, lock, commit and staging as recorded in D-1292.

## 1. What is retried, and which reply counts

Decision: a full second pass of all 269 prompts. Every E reply used for any figure comes from the second pass
only. The first pass's 181 reply records are used for nothing: not for E, not for QS, not as a fallback, and are
never opened by anyone for a figure. The first pass is reported on its own line as counts (269 asked, 181 records,
six items exit 124, integrity not set, its billed minutes and USD).

Reasons:

1. The partial first-run replies are not usable as the pass's evidence. Every one of the six items ended at exit
   124 with no result.json, so no item of the first pass is "at exit 0 with integrity passed", which is what the
   steps file's result line counts (section 5) and what the B1 pass's 269 replies had (all items exit 0, integrity
   passed). Taking 181 replies from killed items would give E an evidence standard B1 did not have.
2. One source keeps the pairing conditions of addendum point 5 checkable: one factor record for the Shimmer pass
   (resolved model, checkpoint, decoding, allowance 2,048, A10), one pair of start and end times for the fixed note
   line, one replies tree. A mix of two runs would need a merge rule, a second factor comparison and somebody
   reading reply records by prompt id to find the 88; none of that is registered.
3. The stager cannot stage only some prompts: `causal_b1_stage.py` holds the staged parts to `--expect-count` and
   refuses unless "the staged parts hold every question once" (lines 266 and 267), and it reads the cloud subset as
   its order source. Staging only the missing 88 would need a new tool with fixture proofs and a check, plus a role
   session that reads which prompt ids have a record. That is slower than the roughly 55 extra machine minutes the
   full pass costs, and it is a second fix, where D-1088 allows the shortest one.
4. No selection is possible: the rule (second pass only) is fixed here, before any causal Shimmer reply was opened
   by anyone; the lead has counts and hashes only (Result line 11:09). Nobody can choose between two replies of one
   prompt, since the first is never read.
5. Rule 21's retry line ("one identical retry rule for every arm: the same number of retries for the same causes,
   declared in the pre-registration, and no arm gets a retry another does not") is met by declaring the rule by
   cause for every arm (section 5 below, point R1): a staged item ended by the light path's item time limit is run
   again once. B1 had no such item (six of six at exit 0), so it gets no retry and loses none.

Prereg lines that allow it: the prereg registers no retry and no relaunch rule of its own (only the read time and
rule 13 in section 6, line 181 to 183), so the rule is added by a dated addendum before any reply is read, as the
prereg's own notes of 3 December were. Rule 13 (line 182: "Questions unfinished at the read time keep running and
are read on their own line under the same rules") is the base: on the light path a killed item cannot keep
running, so "keeps running" is read as "is run again unchanged", on its own line. Rule 20 (section 5, line 151):
E still gets every figure. D-1088: the cause counted unpaid, one fix, one retry, no question while the caps hold.

Scoring then selects, for each of the 269 prompts, the second pass's reply record if its item ended at exit 0 with
integrity passed; a prompt with no such record is F for E (rule 21: "no reply because the run never happened"),
counts wrong (rule 20), and QS takes B1's label for it by the registered rule (prereg line 82: the system arm
unreadable gives B1's label). Nothing in sections 4 and 5 of the prereg changes.

## 2. Sizing so no item can reach its limit

Per machine: m1 holds 135 prompts, m2 134 (the stager's deal by pairs, unchanged).

| Value | Set to | Why |
|---|---|---|
| Machines | 2 A10, m2 65 s after m1's launch_intent line | at most 2 for this run under the 4-machine limit (D-1232) with dev36 d06 to d09 ending about 11:30 to 12:10; addendum point 5 refuses another machine type; rule 27 (at most 3 requested at once) holds |
| `--parts` | 9 a machine, 18 items: m1 nine of 15; m2 eight of 15 and one of 14 | `deal`: size, extra = divmod(n, parts), the first ones larger (lines 170 to 176); parts up to 26 allowed |
| `--item-minutes` | 20 | a 15-call item takes about 9 minutes at the measured 30 s a call (7.5 of calls, about 1.5 of model load) and about 13.3 at 45 s a call (11.25 plus 2); 20 minutes holds an item up to about 72 s a call on average. Margin over the 45 s worst case: 50 percent |
| `--run-minutes` | 120 | after it no new item starts (light_run line 930, the STOP file line 958). Remote time per machine: about 8.2 setup plus 9 x 9 = 89 minutes expected; at 45 s a call 8.2 plus 9 x 13.25 = 127.5, the last item starting at about 114 minutes, inside 120 |
| late wait | 2 x 20 + 5 = 45 minutes | light_run line 962; covers the item in hand at the deadline (at most 20) |
| longest follow | 12 + 120 + 45 + 4 = 181 minutes | the steps file's formula |
| `--hold-minutes` | 100 | reaper end = cap / rate - 10 = 1.95 x 100 - 10 = 185 minutes (light_run line 704, RESERVE_MINUTES 10), at or above the 181 follow. Hold 98 is the least that fits (181.1); 100 leaves 4 minutes |
| Guard forecast | 100 x 0.02795 = 2.795 a machine, 5.59 for two | 1.29 an hour x 1.3 |
| Cap | 100 x 0.041925 = 4.19 a machine, 8.39 for two | 1.5 x the forecast |
| Expected real spend | about 2.1 a machine (about 97 billed minutes), about 4.2 for two; at 45 s a call about 3.0 a machine, 6.0 for two | 1.29 an hour |

Why 9 parts and not fewer with a longer item limit: 6 parts of 22 or 23 calls would need item 30 (17.25 minutes of
calls at 45 s plus the load), a late wait of 65, a follow of 201 and hold 109 (cap 9.14 for two) to save about
three model loads (about 4.5 minutes a machine). 9 parts gives the smaller cap, and a lost item costs 15 prompts,
not 23.

Money:

- Step: the Shimmer pass's first try (about 62 billed minutes a machine, about 1.3 each, about 2.7 real; the
  ledger's own figure goes in the forecast line) plus the retry's caps 8.39: about 11.1 at most, under the 50 USD
  step pre-approval (D-1127, config/loop_spend_limits.json `step_preapproved_usd` 50.0). The guard's own step rule
  reads the launch forecast: 2.795 a launch, far under 50.
- The pass's own cap line: the prereg (D-1262 note, line 244) and addendum point 7 say "the Shimmer pass keeps its
  own cap 5.00". The retry's caps are 8.39, so that line must be restated before launch (section 5, point R4). It
  is the loop's own forecast line, not an operator limit; D-1127 approves every step up to 50 USD, and D-1088
  lets the retry go without a question while the step caps hold. No new money and no guard change is asked.
- 750 limit (Lambda only, D-1288; the guard admits up to 749): spend about 715, running caps d06 to d09
  4 x 4.064 = 16.26. Worst case if all four dev36 machines closed at their full caps before the launch:
  715 + 16.26 + 8.39 + 0.1505 x 4 = 740.3, fits. Likely (d06 and d07 closed at about 0.6 each, d08 and d09 still
  running): about 716.2 + 8.13 + 8.39 + 0.60 = 733.3. The lead reads the guard right before each launch (the steps
  file's reading command); a launch the guard would cut below its cap does not go.
- Slots: m1 only while at most 2 loop machines run, m2 65 s after m1's launch_intent line (the steps file's rule).
  d06 and d07 are the first to end; the retry takes their two slots.

## 3. Staging and launch

Role B must stage again. The first staging (cs1, 3 parts) cannot be re-cut by the lead (only role B may open a
prompts file), and the stager refuses an existing staged folder ("nothing is overwritten", line 212) and an
existing hand-back file (line 213).

The stager command of the steps file's O3, with only these arguments changed (stager copy still held to 449dca7c):

```
--staged RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER_RETRY\staged
--passes RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER_RETRY\passes_causal_shimmer.json
--parts 9
--prefix cs2
--handback RR\_handoff\BCAUSAL_SHIMMER_RETRY_STAGED.json
```

Unchanged: `--code RR\B\code_causal_shimmer` (the worktree at 35ecbe91 role B already has), `--subset`,
`--subset-sha256 72581435...`, both `--full` and `--full-sha256`, `--expect-count 269`,
`--expect-sets cladder=144,corr2cause=125`, `--form fields`, `--machines 2`,
`--commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1`, `--workload-tar` and `--items-json` (the copies already in
`_xfer\lead_to_B\causal_shimmer_stage\`, 926060bb and 783fd2f8).

Expected hand-back: 18 items cs2_m1a to cs2_m1i (15 each) and cs2_m2a to cs2_m2i (15 x 8, then 14), 269 prompts,
cladder 144, corr2cause 125, passes SHA-256 20975088 (the stager writes the same content), a new staged_digests
SHA-256. The same 269 prompts in the same order on the same machine as cs1 (the deal to machines does not depend
on `--parts`); only the cut into items differs.

Request route (D-1271, as the R2 that worked at 09:55): a new request `REQUEST_ROLE_B_CAUSAL_SHIMMER_RESTAGE.md`
built from `REQUEST_ROLE_B_CAUSAL_SHIMMER_STAGE.md` in its R2 form; a new pinned runner from the same make_runner
route as `run_causal_shimmer_stage_r2.py` (d0635b65), which checks the four `_xfer\B_to_C` files inside the runner
first and then calls the stager with the arguments above (the argument list lives in the runner, so the runner's
SHA-256 is new and is recorded); no command line names a prompts file; no env prefix. Placed by the place script
into a new folder `_xfer\lead_to_B\causal_shimmer_restage\`. Start file `start_b_causal_shimmer_restage.cmd`
(CRLF, allow-listed, `role_start_check` PASS), started through `tools/loop/role_starter.py`. The first staging
took about 4 minutes (09:55 to 09:59).

Lead after the hand-back (the steps file's section 4, with these changes):

- Passes: keep the existing `M\external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json` (20975088); the
  restage hand-back passes file must hash to the same value, else STOP (decided 3 Dec after the Opus check).
- Dry check: the steps file's command with the staged path STR and the 18 item ids; must print `missing []`,
  `decoding None`, the component decision, and 18 items summing to 269 equal to the hand-back.
- Launches (logs `m1_retry.log`, `m2_retry.log`; start file `start_causal_shimmer_retry_launch.cmd`, CRLF, its
  SHA-256 in the forecast line). Against the steps file's two commands only these change:
  `--staged <STR>`; `--items cs2_m1a,cs2_m1b,cs2_m1c,cs2_m1d,cs2_m1e,cs2_m1f,cs2_m1g,cs2_m1h,cs2_m1i` (m2 the
  same with m2); `--purpose causal-shimmer-r-m1` and `causal-shimmer-r-m2` (they match the guard PURPOSE pattern,
  tools/loop_budget_guard.py line 79); `--hold-minutes 100 --run-minutes 120
  --item-minutes 20`; `--b1-passes external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json`. Unchanged: commit 35ecbe91, pin 56eedc87, install lock
  2e585327, `--arms B1`, `--types gpu_1x_a10`, `--out output\light_runs\CAUSAL_SHIMMER`, and the component text
  word for word: "causal Shimmer arm E, new Shimmer 35ecbe91, D-1245".
- light_run.py must still be a7c40f85 and light_remote.py 749f25de at launch (the same blobs as both earlier
  passes); the lead hashes them in the forecast line.
- Forecast line in DECISIONS before the launch (own decision id): the addendum of section 5 with its hash, the new
  staged_digests, runner and start file SHA-256, the guard reading, forecast 5.59, caps 8.39, the worst case sum,
  T0r and the read time.
- One relaunch, 60 s later, only for a machine that never started (the steps file's rule, unchanged).
- Fetch fallback if a controller dies: `light_run.py fetch --name <machine> --out <run folder> --wait-minutes 15`
  at launch + 170 minutes (memory note: a transport stop usually leaves the job running on the machine).

## 4. Read time and late items

- The first pass's read time (T0 + 120 = 12:09) is not moved and is not reused. At 12:09 its line is written as it
  stands: six items stopped at the item limit, 181 of 269 records, not used for any figure (section 1), the 269
  prompts read on a later line of their own (rule 13).
- The retry has its own T0r (m1's launch_intent time from the clock) and its own read time T0r + 195 minutes,
  written in the forecast line before the launch and never moved. 195 covers the longest follow (181) plus m2's
  offset and the download. Addendum point 7's "T0 plus 120 minutes" was sized for a pass of about 45 minutes
  remote; the retry's expected remote time is about 89 minutes and its worst case 127.5, so 120 would cut it.
- Early read, declared now: the read is taken at the read time, or as soon as both machines have exited and all 18
  items are at exit 0 with integrity passed, whichever is first. With every item complete nothing is left that the
  time of reading could change. If any item is not at exit 0 with integrity passed, the read waits for the read
  time. (If the Opus check of the addendum refuses this clause, the read time alone stands.)
- At the read: one snapshot of the two retry run folders. Result line: per machine remote_exit, items at exit 0
  with integrity passed (of 9), reply records counted with `causal_b1_replies_digest.py` 477e71db (counts and
  hashes only), billed minutes and USD, termination confirmed. The lead computes and reads no causal figure.
- Late items (rule 13): an item not at exit 0 with integrity passed at the read (stopped by the run deadline, a
  lost machine, or the limit again) is not dropped. Role C scores at the read with what is in: E gets every figure
  with the missing prompts as F and wrong (rule 20), the line "incomplete: n of 269" beside it and no outcome word
  for that set (prereg line 143). The missing whole staged items are then run again unchanged (the same cs2
  folders, commit, pin, settings) on one A10 under their own forecast line and read on their own later line; the
  first figure stays on the record beside the later one. That later launch is a new D-1088 case (cause counted
  first), since D-1088 gives one retry per stop.

## 5. Addendum to the prereg (text to append; one or two Opus checks before the launch, as the lead names them)

```
## Note of 3 December 2026 (D-1292 result, D-1088 procedure): the Shimmer pass's item-limit stop and its one retry

Written before any causal Shimmer reply or figure was opened by anyone; the lead holds counts and hashes only.
The Shimmer pass launched at 10:09 (D-1292: 269 fields prompts in six staged items cs1_m1a to cs1_m2c, item limit
15 minutes) ended with both machines at remote_exit 0 and all six items stopped by the light path's item time
limit (exit 124 at 900.1 s, integrity not set); 181 of 269 reply records came back, about 30 s a call. Where this
note and sections 6 and 7, the D-1247 addendum point 7 or the D-1262 note differ, this note wins.

R1. Retry rule, every arm alike (rule 21). A staged item ended by the light path's item time limit, or never
    started because its machine or the run deadline stopped first, is run again once under this rule (items still
    unfinished after that retry fall under R6, rule 13, each later run under its own decision line), unchanged in prompts,
    commit, pin, install lock, passes file, decoding and machine type; only the cut into staged items and the
    time settings may differ. The rule holds for B1, E and any later local pass. B1's pass had no such item (six
    of six at exit 0, integrity passed), so B1 is not run again and its replies digest afdb0420 stands. No retry
    is given for a reply's content, form or length.

R2. Which reply counts. The retry runs all 269 fields prompts again, at 35ecbe91, staged again by role B with the
    pinned stager 449dca7c (fields form, 2 machines, 9 parts a machine, prefix cs2, 18 items of 15 or 14
    prompts; the same prompts in the same order on the same machine as cs1). For every prompt, E's reply is the
    retry's reply record, from an item that ended at exit 0 with integrity passed, and no other. The first
    launch's 181 records are used for no figure, no label and no fallback, and are not opened; that launch is
    reported on its own line by counts (269 asked, 181 records, six items at exit 124, minutes and USD), never
    compared with anything. A prompt with no retry record is F for E and counts wrong (rules 20 and 21); QS
    takes B1's label for it by section 4's rule. The composition rule, the quote check and section 5 are
    unchanged.

R3. Factor record. The Shimmer pass named in the D-1247 addendum point 5 is the retry: its factor record is the
    one compared with the B1 pass's, and the fixed note line beside every JOINT figure names the retry's start
    and end times and adds "an earlier launch of this pass was stopped by the item time limit and is not used".

R4. Machines, time and cost. 2 A10, 65 s apart, hold 100, run 120, item 20 minutes (an item of 15 calls takes
    about 9 minutes at 30 s a call and about 13 at 45 s). Guard forecast 2 x 2.795 = 5.59 USD, caps
    2 x 4.19 = 8.39 USD, expected about 4.2. The line "the Shimmer pass keeps its own cap 5.00" reads: first
    launch 4.95 (spent about 2.7), retry 8.39; the step stays under the 50 USD pre-approval (D-1127) and the 750
    USD limit, with at most 4 loop machines running (D-1232).

R5. Read time. The first launch's read time (12:09) is not moved; its line is the stop above, and its prompts are
    read on the retry's line (rule 13). The retry's read time is T0r + 195 minutes, T0r being its first machine's
    launch_intent time, written in DECISIONS with the forecast line before the launch and never moved. The read
    is taken earlier only if both machines have exited and all 18 items are at exit 0 with integrity passed.

R6. Late items (rule 13). An item not at exit 0 with integrity passed at the read is not dropped: role C scores
    at the read with its prompts as F ("incomplete: n of 269" beside the figure, no outcome word for that set),
    and the missing staged items are run again unchanged under R1's limits and read on their own later line,
    the earlier figure kept beside it.

R7. What does not change: the 269 ids, the draws, the prompt forms, the commit 35ecbe91 and its label, the
    component text, the passes file (20975088), the pin and lock, the A10, the B1 replies and their digest gate
    (D-1290), the scoring rules and outcome words, who scores (role C, once, after this pass).
```

Point for the lead on R1's last clause ("is run again once") against R6: R6's later run is the rule 13 line for
items that never produced an exit 0, and it needs its own decision line; R1 alone gives one retry.

## 6. Order and time (all unpaid until the launch)

1. Now: append section 5 to the prereg after its check, record it in DECISIONS with its SHA-256 (about 10 minutes).
2. In parallel: the restage request, pinned runner, start file; role B session (about 5 to 10 minutes).
3. Hand-back read (counts), passes hash, dry check with 18 ids, start file, guard reading, forecast line.
4. Launch m1 when at most 2 loop machines run (d06 and d07 ending, about 11:30 to 12:10), m2 65 s later.
5. Expected: both machines back about 100 to 105 minutes after launch; read time T0r + 195, or earlier under R5.

Mode: back to back (BACK-TO-BACK-A); nothing here waits for the operator.
