# Amendment to BETA_PREREG.md section 5 (the validators): red line source, 26 November 2026

Decision ids: D-991, D-992 (Seckin 26 Nov 2026 19:02).

## What changes

Section 5 lists "red line source present" among the validator checks of the generation trial. From the next generation on, that check accepts only the sources `entered` and `inferred_history`, and `cannot_tell` is a valid answer, not a failure. The earlier single source ("from the document") is no longer accepted as a red line source.

The rule behind it (Seckin 26 Nov 2026 19:02, D-991, D-992): A red line has two sources only. (a) Entered: the advised party gives it. (b) Inferred from earlier rounds' texts: what the party asked for again and again and never conceded. With one round and nothing entered the answer is 'cannot tell'; the system must say so and is scored correct for it. A firm wording inside a single round is recorded as 'claimed, unconfirmed', not as a red line. (a) needs a red-lines input per item; (b) needs at least two earlier rounds' full texts; today items carry neither (D-664; NEG_ROUND2_D798.md row 2).

## What does not change

- `docs/loop/stages/BETA_PREREG.md` itself is not edited. Its hash is bound to the running attempt 4 (c8381696...), so this separate file carries the change.
- Attempt 4 is judged under the text of BETA_PREREG.md as bound. This amendment does not apply to attempt 4 and changes no figure of it, including the 0.70 switch threshold.

## From when

It applies from the next generation after attempt 4 ends. Code and config follow on a branch after attempt 4 ends (see AM-5 in `docs/loop/stages/NEG_PLAN_AMENDMENTS.md`).
