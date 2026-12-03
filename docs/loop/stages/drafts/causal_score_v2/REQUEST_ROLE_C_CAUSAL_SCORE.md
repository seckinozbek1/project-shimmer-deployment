# Request to role C: score the causal local arms once (B1, E and QS) with the one pinned runner

written: WRITTEN
answer_by: ANSWER_BY (the ACK line within 5 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_handoff\ACK-REQ-CAUSAL-SCORE-20261203.md` (one line: "taken" and the time from your own clock) before step 1.

Written 3 December 2026 under the causal local arms pre-registration `CAUSAL_LOCAL_ARMS_PREREG_20261202.md`
(sections 4 and 5, the D-1247 addendum, the notes D-1262, B4 and B5, D-1289, and the retry note R1 to R7), D-1290
and D-1293, and the operator rule G-20261203-1301 (role C runs one pinned runner and nothing else). One session,
unpaid: no model call, no API call, no web request, no embedding. You score once. Nothing from the first Shimmer
launch is delivered to you or used (R2).

## 0. Command rules

1. You run exactly the three commands below (the clock, the hash check, the runner), each once, as written. Any
   other command is a STOP.
2. Every path is inside double quotes, written out in full. No Glob tool. No Read of any file under `_xfer\` with
   the Read tool; the runner reads what it needs.
3. A hash that differs is a STOP. The runner's own exit code is not a STOP: you report it.

## 1. The time (for the ACK and the hand-back)

```
py -3.12 -I -X utf8 -c "import datetime; print(datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %z'))"
```

## 2. Check the runner (one command)

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_C\causal_score\run_causal_score.py" SHA256
```

It must print `RUNNER_SHA256` (lower case, no spaces); else write STOPPED and STOP.

## 3. Run it (one command)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_C\causal_score\run_causal_score.py"
```

The runner checks its inputs and pins, unpacks the code the retry ran, runs the B1 digest gate and the E digest
check, judges every staged item, then scores: merges the 24 judge outputs, restricts to the 269 drawn questions, composes QS by the existing
composition rule, writes the rule 21 rows (benchmark/baselines/causal_score_rows.py 6e43d344, D-1302), and runs the
prereg section 5 figures and words (QS against B1 the worded primary, E against B1 secondary), and writes `_handoff\CCAUSAL_SCORE.json` (or `_handoff\CCAUSAL_SCORE_STOPPED.json`
on an integrity stop) itself, with every step's exit code and printed counts. Exit 0 complete, 2 stopped at an
integrity check, 3 incomplete.

## 4. After the runner

Write one line into `<USER_HOME>\local\shimmer-roles\_handoff\CCAUSAL_SCORE_SESSION.txt`: the runner's exit code,
the hash printed in step 2 and the time from step 1's command run again. Then STOP. On a step 2 stop write
`<USER_HOME>\local\shimmer-roles\_handoff\CCAUSAL_SCORE_STOPPED.json` (status `stopped`, the time, step 2, both
hash values) and STOP.

## 5. What must never come back to the lead

No reply text, prompt text, item id, answer key, label, field value, refusal reason by kind or digest-list line.
The runner writes counts, digests and exit codes only; you add nothing to them.

## Notes for the lead

(Cut at placement.)

- NOT placeable: `TO_FILL` in section 3 (the scoring steps). The runner `run_causal_score.py` (a4b4179c, 25,214
  bytes, written by make_runner.py) carries only the steps whose tools exist and are pinned, and records the rest as
  `not_built`, ending exit 3 with no figure. Missing: the prereg section 10 item 3 rows adapter (no file, no
  DECISIONS record), a per-item merge of the 24 judge outputs (judge takes one prompts file and one pass folder and
  overwrites `answers_<set>.json` and `judgements.json` in its `--out`), the 269-question scope (`label-fields` labels
  the whole items table, 432 and 250, and `decide` takes `planned` from the draw's 432 and 250 and needs a FIELDS
  a-arm, so it cannot judge QS against B1 as written), and the builder-safe summary.
- When those exist: add their steps to make_runner.py's template (literal argv), rerun make_runner and the dry run,
  put the new runner hash in place of `RUNNER_SHA256`, remove TO_FILL.
- The runner refuses to start when `C\causal_score` or either hand-back file exists, so it runs once.
- The E digest list and manifest (a00a2d6f, ee8b5704; files m1 203, m2 202, reply records 269) were made by a helper
  at drafting; record them in DECISIONS before placing.
- Before role C runs: the addendum point 5 factor-record comparison (lead, tools/factor_record.py), and the
  held-out opening entry (CAUSAL_PROBE_ROLE_C.md section 2 item 4 wants it committed before C scores; one session
  cannot wait for that, so the lead writes it from its own records or a separate step does).
