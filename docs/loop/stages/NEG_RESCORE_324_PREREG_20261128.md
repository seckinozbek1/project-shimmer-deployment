# Pre-registration: re-score of the earlier synthetic negotiation figures on the dedup-kept ids (beta row 24, #324), 28 November 2026

Status: FINAL (28 Nov 2026, 08:49 +03:00; no id has moved and no re-scored figure exists). Earlier: DRAFT, 28 Nov 2026 03:16. The role B id hand-over and the role N re-score start only after this file is FINAL. D-1054 (the Fable plan), D-1055 (the two blind Opus verdicts).

## What is re-scored
- Saved outputs only. No model runs, nothing is generated, no call is paid. The scorer is the same commit that produced the original figures (named at FINAL, from the original score records).
- Sets: development sets only (dev_1, pilot_1, c4pilot_1). c4val_1 is included only if its record confirms it is a development set. NEG_ROUND2_D798.md line 175 already routes it to role N through lead_to_N, which suggests so, but this is checked before FINAL. If it is a validation or holdout pool, it is left out.
- Rounds: round 1 and the development part of round 2. d798_part1, which round 2 scored, is cut from the validation pool. It is left out of this re-score: its ids never reach a folder the lead can read, and re-scoring it could count as a look. If it is ever re-scored, that is a separate decision by the existing B to S to N route.

## Exclusion rule (fixed now)
- An item is kept if role B's D-798 dedup kept it, and dropped if role B dropped it (the D-853 rule: the pool member of each cross pair is dropped; earlier sets stay).
- D-823's 5 earlier-only pairs were "recorded, not acted on". They stay kept. No new drop rule is introduced. Their count is reported beside the figures.

## What is reported
- Each re-scored figure is reported beside its original on the same measure. It never replaces the original.
- No bar decision changes, and no look counter moves. The label is "kept items only, re-scored from saved outputs" (D-906).
- Counts: items kept and dropped per set, and the 5 earlier-only pairs.

## Route (D-1054 route (c))
- Role B writes one kept-ids file per included development set to a named path in _xfer\B_to_lead_dev. The files hold ids only, with the SHA-256 of the sorted ids and the counts. Exact input paths come from role B's DONE files. No validation or validation_strata id is written anywhere the lead can read.
- The lead copies those files byte for byte to _xfer\lead_to_N, with INPUT_SHA256.txt. Role N re-scores and hands back figures and counts to _xfer\N_to_lead.

## Before FINAL
- Confirm c4val_1's set status.
- Confirm which sets round 1 and round 2 scored.
- Name the scorer commit and the saved-output folders.
- Record whether the D798DEDUP Part A export (NEG_ROUND2_D798.md lines 154 and 163) already put validation candidates in B_to_lead_dev. If it did, that is recorded as a past exposure and nothing more is read.

## Limits stated plainly
Synthetic, development-only figures. The generator and the labellers share a model family. This re-score is a reporting correction, not a new measurement.

## Record checks (28 Nov 2026, 04:46, D-1056 progress line)
- c4val_1: a development set (D-710). It stays in.
- Round 1 scored c4pilot_1 and c4val_1. Round 2 scored d798_part1, which stays out, and re-ran c4pilot_1 and c4val_1 as development.
- Scorer commit of the original figures: not recorded. Before FINAL it is taken from role N's score records (counts and commits only); the round 1 output folders are named then too.
- The D798DEDUP Part A export of validation candidates was only requested; no record shows it ran or was read.

## Filled at FINAL (role N's own records, N_SCORER324.json, counts and commits only, 28 Nov 2026, 08:49)
- Each round is re-scored with its own original scorer commit. Round 1: tools/score_neg_advisor.py at 018e39faa3d6e29fbfdb58bcee33cf5d210bc54e. Round 2, development: 9b6e0400235c6639bf321705096fa4e843d7ef2b.
- Round 1 saved-output folders (role N side): c4pilot_1, c4val_1_a, c4val_1_b.
- Item counts before the dedup: round 1 has c4pilot_1 24 and c4val_1 40; round 2 development has c4pilot_1 24 and c4val_1 33. The re-score reports kept and dropped beside these.
- Sets: dev_1 and pilot_1 are in the route only if role B's DONE files list kept ids for them; the rounds above scored c4pilot_1 and c4val_1.
- Nothing in this file changes after the first re-scored figure exists. A later change is a new dated file.
