# D-992 part 2: the unpaid repairs, plan (27 November 2026, Fable, planning only)

Proposed by Fable (read-only). Applied only after two blind Opus agents approve it. Unpaid parts only; any paid part is priced here and needs its own two-agent go and the operator's evet line.

Headline: repairing the reader will probably not un-refuse the bare model. D-931 has 77 of 197 rows answered and 19 lost by the reader; even with all 19 back, 96 of 197 are answered, so 51.3 percent stay unanswered, above the alarm's "more than half" (odd_alarm, tools/neg_reading_check.py). The honest figure is a count, not a score.

## 1. The bare-model re-read
- From: role N's saved bare-model pass of the 31 untouched items (Lambda run NEG_cmp_unt_b1, D-931) and its prompts file; the 15 Nov pilot pass second.
- With: tools/reread_replies.py advisor, then tools/neg_reading_check.py score.
- Out: answered rows of 197 and of 132 (the cloud's 20 items), drops by field and reason, old beside new. M1, M10 and M4 appear only if the alarm clears.
- Likely fault: reread_replies.py around line 179 reads proposals.id with plain _read, while reasons go through _cited (integer or trailing number as the one known id, D-656). The reading sample also declares "proposals as an object keyed by id" a form not taken. Which holds the 19 is unknown, so a count comes first.

## 2. Bare and cloud on all development items
- The 20 of 31 is by design: CLOUD_SUBSET_SIZE = 20 (D-606); score_neg_advisor.py around lines 1644 to 1661 refuses cloud answers outside the subset.
- Unpaid only where replies are saved: the 31 untouched (bare all, cloud 20) and the 15 Nov pilot (cloud on 14).
- Paid, plainly: cloud about 0.066 USD an item (1.3155 for 20), about 0.7 USD for the 11 missing untouched items; bare on a rented GPU about 0.9 USD fixed plus about 0.02 an item. No record found of bare or cloud passes on c4pilot_1 (24), c4val_1 (40) or d798 parts 1 to 3 (94); if none exist, the full set is about 10 USD cloud plus about 4 USD bare. Not in this plan's unpaid scope.

## 3. Pre-registration
A new dated file, docs/loop/stages/NEG_B1_REREAD_PREREG_20261127.md, committed before the request; no bound file edited. It holds: the measure, set digests, tool hashes and D-931's settings (kept_marked, k 1, direct); no target: indicator only, alarm threshold unchanged; the reader change as form-only, applied to every arm, with system and cloud re-scored to show whether they move; the old reading (77 of 197, refused) printed beside the new, never "pass"; the look logged in NEG_ITERATION_LOG.md.

## 4. Role N request (in _xfer/lead_to_N)
- Step A, existing tools only: `py -3.12 -X utf8 tools/neg_reading_check.py check`; `py -3.12 -X utf8 tools/reread_replies.py advisor --prompts <B1 prompts> --run <B1 pass> --out <outside repo>`; the same with --texts for the cloud and --run for the system.
- The smallest new tool: tools/neg_reread_diag.py, counts only: splits dropped proposals.id entries by form (integer, unique trailing number, keyed object, no id, other) and counts replies at the output allowance. Proof: one numbered check on the reading sample (neutralise, fail, restore, pass; prints no id or text).
- Step B, after the lead's reader fix on a branch (a new sample case, checks 697 to 699 rerun): re-read, then neg_reading_check.py score with D-931's arguments.
- Hand-back N_B1_REREAD_HANDBACK.json: commit, tool and prompt hashes, set digest; rows and drops by field and reason per arm, old and new; bare answered of 197 and of 132, alarm state, figures with intervals only if not refused; system (0.393, 0.299) and cloud (0.381, 0.295) reproduced or not; rule tests 14 of 14, reading check result, 0 calls, 0 USD; per development set: items, and which arms have saved replies.

## 5. Already done
The retirement (D-995, D-996, both amendment files); the system on the cloud's 20 items (D-932); the seen-item cloud reading (D-931); the wrapper and sample (NEG-READING-A).

## Not checked by Fable
Role folders (which reason holds the 19; whether bare or cloud replies exist for the C4 sets and d798 parts); whether parts 1 to 3 count as development; D-931's comparison script (outside git); whether any freeze pins reread_replies.py's hash; the API ceiling room today.
