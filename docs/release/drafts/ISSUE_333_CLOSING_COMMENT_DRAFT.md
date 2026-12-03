# Closing comment for #333 (draft; post only with the operator's word)

Final check of the v1.0-beta, done.

- Version: 1.0.0b1 (VERSION and CITATION.cff together, check 314), date-released 2026-12-03, CHANGELOG entry added. Commit 935d6673a62369771a1ba5000c6caecbb8af5d3f.
- Final gate on that commit (rented A10, `suite_launch` kind gate, D-1177, D-1306): 636 checks, 619 PASS, 6 SKIP (1, 145, 292, 306, 310, 341), exactly the 11 known reds (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348), nothing unexpected, nothing missing, not timed out; 63 billed minutes, 1.35 USD, termination confirmed. No code change after it.
- Tag: v1.0-beta (annotated), made locally on 935d6673. Public push, public tag and GitHub release wait for the operator's push word (D-1318).
- Release text: docs/release/RELEASE_NOTE_v1.0-beta.md (after the language and accuracy checks); figures from records only, each with its Shimmer version. Two development results are still to be filled before it goes out: TO_FILL_C2 (dev36 rerun) and TO_FILL_CAUSAL_FIX1 / TO_FILL_CAUSAL_CONSTRAINED (causal steps).
- Clean install from the README alone: not done in the beta; moved to v1.0 with #211 and #155 (DECISIONS entry of 3 December 2026, 14:14).
- Cost: 1.35 USD against the 2.62 USD estimate and the 2.0 USD approved (D-1306).

Closing as done, with the clean install moved to v1.0.
