# REQUEST_ROLE_B_D1098_COUNTS

You are role B. Step D1098_COUNTS, unpaid: no build, bundle, score, adapter run, model call, launch or look line. Read ROLE_B_GATE.md first and keep its rules. Your answer and the hand-back hold counts, digests and fixed names only: no id, no label of a single item, no text.

Input: your own hand-back of 29 Nov 2026 16:51, `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1096_SETCHECK_DONE.json`, and your own work folder of that session (B\d1096_setcheck_work), plus the files it lists. The lead's decision D-1098: the ContraDoc beta headline is design (ii) (one document per group by the rule in step4 of that hand-back, 40 documents, chosen ids 78b86e76) minus the 6 documents that hit any leakage rule; the 6 are never run.

1. From design (ii)'s 40, remove the 6 hit documents. Report for the remaining 34: documents, groups, documents per class (contradictory, not contradictory), and the SHA-256 of their ids in both forms (first form: sorted ids joined by LF, no trailing LF; BDRAW1 form: one per line with a trailing LF).
2. For the 6 removed: the count per class, the SHA-256 of their ids in both forms, and for each of the 6 (as an index 1 to 6 in sorted id order, not the id) the rules it hit and the comparison sets.
3. For the closed final claim set b0a942ad: the number of its documents that the 6 hit, and the SHA-256 of those final-set ids in both forms. Do not open the final set's texts or labels beyond what your 16:51 check already computed; take the ids from that check's own records.
4. Check that the 34 hold no hit in any rule against any comparison set (from the 16:51 results; no new embedding run unless the records cannot tell, then say so and STOP).

Write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1098_COUNTS_DONE.json` with the Write tool (do not overwrite an existing one): session, time, status, inputs_sha256, and the four results.

STOP. Report in your answer only: status and the four counts (34 split, 6 split, final-set hits).
