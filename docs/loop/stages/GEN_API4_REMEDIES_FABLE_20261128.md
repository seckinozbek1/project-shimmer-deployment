# GEN_API4 remedies per residual cause: Fable's plan, 2026-11-28 19:44 +03:00

Planning only. Fable read the code at 77e7025e (worktree wed-genapi4) and the per-item counts of S_GENAPI2_DIAG2.json; it wrote nothing. Open choices O1 to O8 go to two blind Opus approvers.

## Counts given

Example rule on (as run): zero-problem items 0 of 6. Example rule off (sizing only): 1 of 6; residual codes item_1 words 1; item_2 reply_form 2, earlier_overlap_revision 1; item_3 words 1; item_5 reply_form 2; item_6 earlier_overlap_revision 1. The codes name the cause only, not the field kind.

## 1. What raises each cause and what 77e7025e covers

Common fact: generate_item runs range(retries_per_field), one round (neg_synth_small.py:711); a retry's reply is never asked again.

- words (neg_synth.py:1375-1377, word count outside the band, any call kind). Covered: statement retries show only the statement band (neg_synth_small.py:590); failing-field retries should remove the retry-made hits. Not covered: the reason text gives no direction or count (config 119); title, agreed, chapeau, slot, revision and earlier retries still show all six band lines (config 79-86); the earlier retry context (116) omits that its limit is the revision's.
- residual reply_form (neg_synth.py:1373-1374, a blank field). Blanks come from budget refusal (304-307), at the allowance (320-322), example copy (323-328), a start not kept (488-490, 515-517), a slot count mismatch (369-370), a missing label (_apply 623-638). A blank wording gives two codes. Not covered: (i) title, agreed and chapeau retries still show the WORDING retry example (config 106) with another form, F2 again; (ii) _refresh_statements (685-695) still asks and overwrites all five versions with no retry after it; (iii) a statement unit queued before a refresh asks its old versions (607), so a good refreshed version can be replaced by a blank; (iv) at-allowance blanks.
- earlier_overlap_revision (neg_synth.py:1442-1444: the earlier version and the revision share a five-word run past the kept start). Not covered: neither the earlier prompt (config 98) nor its retry context (116) shows the revision, though the retry reason (135) names it; both calls get the same start and instruction; _retry_order (682) asks the earlier before the revision.

## 2. Remedies (behind one new v2-only key, for example retry_detail: "own_field"; v1 byte-identical; no band, limit or threshold moves)

- R1 (words): the reason text carries the measured count and the field's limit; every retry shows only its own field's band line; config 116 gains "Its word limit is the revision's."
- R2a (reply_form): title, agreed, chapeau and slot retries show the asked label's line from their own call type's example and are checked against it (_example 275-279).
- R2b (reply_form): after a refresh, the statement's failing versions are computed again from the current body; its one retry is spent after the refresh, only on versions failing then.
- R3 (earlier_overlap_revision): the earlier prompt and its retry context show the slot's current revision ("after the opening words, share no run of five or more words with it"); the revision's retry context shows the kept earlier version; revisions are ordered before earliers in a round.
- At-allowance blanks: no remedy (any would raise the allowance).

## 3. Proofs and risks (neutralise, fail, restore, pass, fake client, neg_synth_v2_part4_checks.py)

- R1: a 60-word statement then a 30-word retry; the prompt holds the count and one band line. Risk: slightly longer prompts, budget refusal checked.
- R2a: a fake copying the example's label: blank with the key off, filled with it on. No risk to (a): first prompts unchanged.
- R2b: a slot retry plus a refresh that blanks one version: exactly that version asked, good versions byte-equal. Risk to (d): the pre-registration must say before any reply whether a refresh counts as the one retry.
- R3: a fake returning the revision's tail as the earlier version: code raised with the key off, the revision in the prompt with it on, a compliant fake passes; an order proof. No risk to (c). Design risk: D-1018 says the earlier call carries the title, lead-in and wordings only; amending it needs a decision.

## 4. Likelihood of (b)

Rough: 9 codes over about 516 fields, about 1.7 percent, about 0.23 per item, about 14 percent for 3 of 6 at that rate; halved about 60 percent; cut by two thirds about 80 percent. Fable's reading: about even, with a real chance of a miss. Nothing free can show whether the model obeys, how often it still copies the revision, the at-allowance rate, or how cards 7 to 12 differ. The replay takes the best reply per field, the live path does not.

## Open choices

- O1. One new key for R1 to R3 (recommended), or fold into statement_retry.
- O2. R3 shows the revision to the earlier call, amending D-1018 (recommended), or only the order change and reason text.
- O3. R2b: a refresh is a new first writing and one retry may follow (recommended), or the refresh stays final; state how (d) counts it.
- O4. R1 names the measured count (recommended), or direction only.
- O5. Get the field-kind split of the 9 rule-off codes before building (recommended), or build all remedies blind.
- O6. At-allowance blanks: no remedy (recommended), or an allowance decision.
- O7. Keep (f) as written given about even odds, or put the odds to the operator in the SORU first.
- O8. Extend the v1 byte-identity proof to every new branch.