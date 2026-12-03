# DRAFT: rented suite request for the GEN_API12 runner (v2dev_1 parts P1 to P3, D-1121)

Status: DRAFT (30 Nov 2026, lead preparation, unpaid). Not launched. Nothing here starts a rental; the lead launches it
only after the blind review of the runner is MERGE-OK (see GEN_API12_BLIND_REVIEW_BRIEF_DRAFT_20261130.md) and under the
usual step cap (PARALLEL-LAMBDA-A: up to 5 USD per Lambda step, pre-approved, D-708). Modelled on the GEN_API11 suite
(one A10, 15 to 23 minutes billed, 0.32 to 0.49 USD, three commands).

## What is run
Folder: external/s05/GEN_API12 (gitignored, untracked, like GEN_API11's). The runner is complete as an offline build:
laptop proofs already pass (test_launch.py values 33 of 33, test_fill_check.py 136 of 136, test_close_killed.py 555 of 556
with GEN_API11's one known failure). The full fixture suite in test_launch.py has NOT been run for GEN_API12: this
rental is its first run, so a failing line is expected material, not a surprise.

Commands (tools/loop/suite_launch.py COMMANDS, pinned, in this order, scrubbed environment, GEN_API1_TEST_TREE the clone
at the bound commit):
1. `python3 test_launch.py` : the full suite on the fixture part p1 (positions 17 to 38 of the fixture v2dev_1 folder,
   18 to finish, 4 spares, declared floor 17, so GEN_API9's scripted figures stand), PASS n of n at the end, plus the
   `values` proofs it includes.
2. `python3 test_close_killed.py` : the kill-and-close proofs for GEN_API12_DEV_P1 to P9 (expected 555 of 556, one known
   GEN_API10 route failure; any other failure is read).
(suite_launch.py's optional third command is `test_launch.py b1`; GEN_API12 has no b1, so the manifest uses the two.)

## Manifest (to be filled by the lead, at launch time)
- name: gen-api12-rented-suite; source_folder under docs/loop/private/runner_snapshots/<date>/GEN_API12 with SHA256SUMS
  [FILL: the date folder and the file hashes after the review fixes: launch.py, lead_steps.py, close_killed.py,
  test_launch.py, test_close_killed.py, run_values.json as shipped; fill_check.py and test_fill_check.py run on the laptop].
- commit: the bound commit [FILL: f16924b8 or b7febf48 in full 40 hex; D-1121 context: b7febf48 generated every earlier
  v2dev_1 item, f16924b8 differs only by the v2val_1 strata key; the prereg draft asks the lead to choose].
- instance_type: one A10 (as GEN_API11); minutes_cap [FILL: 30, GEN_API11 needed 23 minutes]; results_dir under
  external/s05/ (gitignored).

## Money
Expected 0.3 to 0.5 USD; cap the smaller of 5 USD and the guard's. Unpaid-failure rule (D-1088): a failed suite counts as
one unpaid failure; fix with one Fable pass, rebuild, retry without asking inside the caps.

## What counts as clean
Both commands exit 0 except the one named known failure; PASS counts printed per command; the termination of the
instance confirmed in the ledger. The lead reads the result lines only and writes the counts in DECISIONS.md.

## What the first run is expected to find (read these first)
- The fixture part now selects by an explicit list with a declared floor (positions 17 to 38, floor 17): the first
  select, preflight, generate, assemble and measure flow, and the hand-back's `positions` and `position_floor`.
- Places adapted without a run: fixture_draw and setup (no draw; the fixture pin is filled as the lead fills the real
  digest), select_proofs (new explicit-list and below-floor cases), the case list in suite(), the refusal and scripted
  proofs that read card positions (now taken from the list, `POSITIONS[0] - 1` where a contiguous start was assumed).
- Disk: the suite needs about 5 GiB plus the 10 GiB floor; the laptop has 12 GiB free, so it is not run here (LAPTOP-DISK-A).

## After a clean run
The lead fills run_values.json for P1 from role S's select (positions 35 to 40, floor 35, 6 cards, cap 2.00, deadline
7145), P2 (41 to 46, 7145) and P3 (47 and 48, deadline at least 2422), checks the parts together with
`fill_check.py --other-part` (no overlap, no gap, floor to 48), writes the three FINAL pre-registrations (each states its
step line and "(e) Cost: a cap of 2.00 USD for this step"), and opens the three intents under the operator's word.
Nothing is launched from this draft.
