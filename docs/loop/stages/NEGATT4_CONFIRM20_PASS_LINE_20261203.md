# Attempt 4 confirmation on 20 items: pass line (written before any C2 result)

Written by the lead at 2026-12-03 18:46 +0300, under D-1334 and D-1335. At the time of writing the dev36 C2 smoke is running, no C2 result has been seen, and the confirmation run has not been built. The items are those of docs/loop/stages/NEGATT4_CONFIRM20_DRAW_20261203.md (CONFIRM20_IDS.txt, SHA-256 e751d768...; 5 items per party structure).

This run happens only if C2 passes docs/loop/stages/ND36_C2_PASS_LINE_20261203.md (with amendment A1).

## What runs
- Shimmer is QS, the quote-checked system (D-1150). It runs as system_advice with C2's config (ce57a0e1, digest 7aafa9e8...), with the same machines path, scorer and composition as attempt 4, composed with attempt 4's stored B1 answers on the same 20 items.
- No other arm is run. B1, QS (attempt 4) and cloud are read from storage.
- A missing or unreadable answer counts as wrong (rule 20). A machine that stops gets one infrastructure fix and a retry inside its cap.
- Every line of the report carries the label: "confirmation on 20 held validation items, after a development fix; the fix was chosen on dev36, not on these items".

## Readers (rule 30, criteria a to e)
- The route is the same as dev36 C2: two blind Opus readers, a third blind Opus look on the items where they disagree, and the majority of three. Arm labels are hidden and order is shuffled.
- Arms read: Shimmer C2 and stored attempt 4 QS, on the same 20 items.
- Yes counts are out of 20.

## Automatic scores
- The attempt 4 scorer, unchanged: M1, M4, M10 and budgeted accuracy for Shimmer C2, beside the stored B1, QS (attempt 4) and cloud on the same 20 items.
- Each difference of Shimmer C2 against stored QS is paired, with a paired bootstrap 95 percent interval (10,000 resamples, seed 20261203).
- Indicator only: n is 20, so no significance claim is made.

## The confirmation holds only if every line holds
1. Reader yes counts for Shimmer C2, out of 20. These are D-1326's dev36 levels scaled from 26 to 20 and rounded up:
   - coherent at least 18;
   - strategy at least 12;
   - logical at least 10;
   - source at least 15;
   - reasonable at least 5.
2. On M1, Shimmer C2's point figure is not below stored attempt 4 QS on the same 20.
3. Integrity: at most 1 of the 20 items has no answer, and it counts as wrong.

If any line fails, the confirmation does not hold. The result is reported as it is, with no second run unless the operator decides it.

The 20 items leave validation after this run, whatever the result; v1.0 refills the set with 20 new items (D-1334).
