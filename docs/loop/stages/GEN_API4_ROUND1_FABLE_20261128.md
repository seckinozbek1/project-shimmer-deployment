# GEN_API4 extra review round 1 (the operator's 18:55 word): Fable on bc696971, 2026-11-28 20:20 +03:00

Read only. Question: every reason (b) would still fail. Residual codes, inferred from counts (the O5 split will confirm): reply_form 4 = start_not_kept blanks at retries (items 2 and 5); words 2 = retry_agreed; earlier_overlap_revision 2 = R3.

## Findings, ranked by threat to (b)

1. A start-check miss is retried with the wrong reason (4 of 9 residual codes). nss 540-542 and 579-581 blank the text; ns 1373 gives reply_form; unit_of (nss 599-601) keeps "reply_form"; _why_text (nss 812) prints cfg 139 ("...write it in different words"), which argues against keeping the start. Fix behind own_field: remember (kind, slot) when the start check blanks a text and use the revision_share or earlier_share reason (cfg 140, 148).
2. The earlier example breaks its own rule: start_kept on it is False (cfg 123: start ends "set by the number", the wording's next word is "of", the EARLIER line goes on "of lamps"). Fix: rewrite the tail with another next word; also removes "at the start of the".
3. C5 may miss the real first-call start cause (7 of 42 revisions failed the start). Likely modes: a punctuation mark on the last kept word (nss 494 compares tokens with punctuation), or quotes around the line. Fix: one sentence in the six start prompts ("Put no punctuation mark directly after the last of these words and no quotation marks around the line."); a counts-only split of the 13 start misses before the pilot.
4. A revision or earlier version rewritten after a slot retry gets no retry (nss 898-911). Fix: treat it as a first writing, as R2b does for statements.
5. The new statement example still has stock five-word runs ("and we are ready to", "we are ready to put", "on that point we will", "we will hold our ground", "so we cannot back it", cfg 121; "the parties agree to keep", "the parties will share the costs", cfg 118, 119). Fix: reword those tails so each window holds a subject word.
6. At-allowance blanks a complete field (nss 364-366): a one-version retry with 128 tokens that writes all five lines gets its only parsed field blanked; an over-long agreed text cut loses its measured count. Fix: blank only when the cut falls inside the last expected field (a later label seen means complete); no figure moves.
7. Codes that surface only after the single round (a slot with a blank revision masks overlap, duplicate and earlier codes, ns 1391-1398, 1428); the chapeau retry context (cfg 128) never says to share no five-word run with the wordings. Fix: add that sentence; accept the rest.
8. earlier_overlap retried blind: the code also fires on a sibling's revision or earlier version (ns 1435-1441), which the earlier prompts never show; reason cfg 150. Fix: list sibling revisions and earlier versions in the own_field earlier contexts.

## Measurement

- (d) "at most one retry": R2b allows first call, refresh, then a retry; launch.py conditional_accepted (1542) reads only the final reply. The DRAFT must state this before any reply.
- (c) is the tightest pilot target: about 14 first revisions in 2 items, 0.90 allows one miss; at the old 17 percent miss rate the pilot passes (c) about 29 percent, at 8 percent about 69, at 5 percent about 85.
- Pilot cap: 2 x 63.8 x 0.003956 = 0.505 USD at the old call rate, above 0.50; fewer statement retries should bring it near 0.35 to 0.45; check the select call bound for positions 7 and 8 against 0.50 before the SORU. A cap stop is not a measurement.

## Estimate

As it stands: (b) 3 of 6 about 50 percent (40 to 60); pilot overall about 40 percent, held down by (c). With fixes 1, 2, 3 and 5: (b) about 65 to 70 percent; pilot overall about 55 to 60 percent. The start-miss split would narrow this more than any further code review.