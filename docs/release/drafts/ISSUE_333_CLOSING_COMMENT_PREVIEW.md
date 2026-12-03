# Closing comment for #333, research preview version (draft; post only with the operator's word)

Final check of the research preview (v0.9-preview), done. The release earlier called v1.0-beta is now the research preview (D-1374).

- Version: 0.9.0 (VERSION and CITATION.cff together, check 314), tag v0.9-preview, created at the public export commit on 4 December 2026. The gated commit was internally tagged v1.0-beta (1.0.0b1); that tag stays private as record.
- Final gate on commit 935d6673a62369771a1ba5000c6caecbb8af5d3f (rented A10, `suite_launch` kind gate, D-1177, D-1306): 636 checks, 619 PASS, 6 SKIP (1, 145, 292, 306, 310, 341), exactly the 11 known reds (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348), nothing unexpected, nothing missing, not timed out; 63 billed minutes, 1.35 USD, termination confirmed.
- Public push, public tag and GitHub release wait for the operator's push word (D-1318).
- Release text: docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md (filled on 4 December 2026; language and accuracy checks before it is posted); figures from records only, each with its Shimmer version. The dev36 reruns C2 and C3 and the causal development steps are filled; neither rerun passed its pass line, and both are reported as they are.
- Clean install from the README alone: not done in the preview; moved to the beta with #211 and #155 (DECISIONS entry of 3 December 2026, 14:14).
- Cost of the gate: 1.35 USD against the 2.62 USD estimate and the 2.0 USD approved (D-1306).

Closing as done, with the clean install moved to the beta.
