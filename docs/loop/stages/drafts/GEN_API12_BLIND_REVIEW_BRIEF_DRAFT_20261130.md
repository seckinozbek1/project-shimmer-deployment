# DRAFT: blind review brief for the GEN_API12 runner

Status: DRAFT (30 Nov 2026, lead preparation, unpaid). Not sent. Modelled on the GEN_API11 round (first reviewer Opus,
NOT-OK with eight findings, then a second reviewer Sonnet, MERGE-OK). Two blind reviewers who have not seen the build
or each other; read-only; neither may run launch.py, call any API, read any role folder, _xfer, benchmark/keys, or any
v2val_1 output (D-1108). Reply with a numbered list: finding, file and line, severity (blocking, fix, note), and a
verdict MERGE-OK or NOT-OK.

## What to review
Folder external/s05/GEN_API12 (read it; do not edit). It is a copy of external/s05/GEN_API11 (read it for comparison)
changed for D-1120 and D-1121: generate only v2dev_1 positions 35 to 48, in three parts (P1 35 to 40, P2 41 to 46,
P3 47 and 48, 6, 6 and 2 cards, cap 2.00 USD each), positions 1 to 34 never selected.

## The contract (check each point against the code and the proofs)
1. Set: v2dev_1 is the only set. v2val_1 and v2pilot_1 are refused by name, any other set is refused, in
   step_values_problems and in set_problems; the set check also needs purpose development. No card of v2val_1 is read,
   and no function draws a folder (no draw_set_folder, no staging).
2. Positions: `positions` is an explicit list in run_values; position_problems refuses a non-list, an empty list, a
   non-integer (string, float, boolean, null, nested), a duplicate, a value outside 1 to 48, a decreasing order, a
   length other than count + spares, and any value below the declared run value `position_floor` (35). The floor is a run
   value, not a number in code; confirm the source holds no 35 and no assembled-positions list.
3. Carry-through: the list and the floor reach selected_cards (list order, ordered[p - 1]), the card position used in
   generate (POSITIONS[position - 1]), not_started_positions, structure_status, the draw summary
   (cards_problems compares it), the manifest/status and the hand-back (`positions`, `position_floor`). Look for any
   remaining use of a contiguous start, FIRST, a first/last pair or START arithmetic.
4. Unchanged guards: D1081_STEP_CAPS (4.99 for exactly 18 items, 2.00 for 1 to 6), the plan deadline formula
   (count x 123 x 9.6 + 60), abandon_stop at most spares + 1, exhausted_stop above it, refusal ceilings, the pilot gate,
   sealed_dir rules, key handling. Diff against GEN_API11 and list every changed hunk; a change outside points 1 to 3 is a
   finding unless justified.
5. Removed machinery (check nothing still depends on it): the earlier-steps chain and earlier_cards_sha256, the wave size
   table, the halves, the kept-40 rule, key-status silence. earlier_cards_sha256 is no longer a run key.
6. Parts together: launch.parts_partition_problems and fill_check.py --other-part (floor to 48, no overlap, a gap listed
   not refused until the last part). Is a gap that is only listed safe for the lead's flow?
7. Names: GEN_API12_DEV_P1 to P9 in launch.py, lead_steps.py, fill_check.py, close_killed.py and the tests; look for any
   leftover GEN_API11 or VAL_ or a1/b1 name that would let a GEN_API11 run file or hand-back pass.
8. Proofs: run nothing paid. Read test_launch.py (values mode: 33 proofs), test_fill_check.py (136), test_close_killed.py
   (555 of 556, one inherited failure). Do the proofs really execute the behaviour, or only inspect source text? Name any
   proof that cannot fail.

## Known open points (the builder already flagged these; confirm or reject)
- The full fixture suite in test_launch.py is adapted but NOT RUN (laptop disk below the floor); its first run is the rented
  suite (see GEN_API12_RENTED_SUITE_REQUEST_DRAFT_20261130.md). Say where it is most likely to fail.
- With 0 spares an abandoned card stops the part (abandon_stop 1). Acceptable under D-1121, or should P1 carry a spare?
- The prereg draft GEN_V2DEV1_26_PREREG_DRAFT_20261130.md names three parts of 18, 6 and 2 and abandon_stop 5, 3 and 2; both
  conflict with D-1121 and with the abandon_stop rule, and its P3 deadline of 2,420 s is below the plan figure 2,421.6 s
  (2,422 needed). Not part of the runner, but note it.
- The v2pilot_1 reuse check stays; there is no v2val_1 reuse check by card (its folder is not read). The foreign_cards seed
  range check is what keeps v2val_1 seeds out. Is that enough?

## Output
Numbered findings, then one line: "Verdict: MERGE-OK" or "Verdict: NOT-OK (n blocking)". After a NOT-OK the lead fixes
with tests and sends a second reviewer a fresh copy, as for GEN_API11.
