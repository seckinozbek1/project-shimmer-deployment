# Pre-registration: the cell claim thresholds for the beta's table measurements (beta row 21, 27 November 2026)

Status: FINAL when committed. It is written before any beta table run, larger SciTab (rows 33 and 35) or table fix re-measure (row 39) exists. Nothing in it is changed after a figure of those runs exists. A later change is a new dated file.

## What is fixed
- `cell_claim` = 0.40. Source: D-870, the grid rule written before any figure, on DEV_scitab_rerun half A (15 tables, 47 claims).
- `cell_claim_not_enough_info_floor` = 0.70. Source: D-896 (the rule) and D-897 (the value), on the same development records.
- Both values sit in config/semantic_thresholds.json under `choice_decision` today, with their notes. They are taken as they stand: from now on they are the beta's ex ante thresholds, not post hoc ones.

## How they are used
- Every beta table run uses these two values, unchanged, live in the run (not applied afterwards to saved records).
- No other value is scored on any beta set. No grid is searched on a beta set.
- The coverage check (D-871) runs on each label output before any figure. Claims below the threshold count as not answered.

## Reported beside each figure
- The label "thresholds fixed ex ante for the beta (this file), chosen on development records in the alpha (D-870, D-897)".
- Claims decided, claims below the threshold, and claims where the floor applied.
- The earlier figure on the same measure, where one exists.

## Limits stated plainly
- Development holds supports and refutes only, so the not-enough-info error rate and the floor's cost in not-enough-info recall were never measured. The larger SciTab set is the first measure of both.
- Both values were chosen on 47 claims from 15 tables.

Decision ids: D-869, D-870, D-871, D-896, D-897, D-1036 (row 39 rides the same thresholds).
