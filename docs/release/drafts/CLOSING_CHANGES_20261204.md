# Closing texts: changes of 4 December 2026 (D-1347, D-1350, D-1374)

Every change made in this pass, one line each. Nothing committed or pushed. Website, CV and live LinkedIn not touched.

## Changes

README.md
1. Status line: "v1.0-beta, version 1.0.0b1" became "research preview, version 0.9.0, tag v0.9-preview" (commit kept).
2. Status sentence: "v1.0-beta is a freeze ... v1.0 measures ... and v1.1 follows" became "The research preview is a freeze ... the beta measures ... and 1.0 follows".
3. First results: TO_FILL_C2 row filled with C2 (`ce57a0e1`) 0.558, 0.583, 0.683, pass line (d) at least 0.70 not held.
4. First results: new C3 row added, 0.558, 0.558, 0.733, blind-reading lines not met, guards held.
5. First results: new CLadder background-sentence row (bare model 26 of 144 against 35 of 144, p 0.016 and p 0.20; calculator not measured).
6. First results: new Corr2Cause fix2 row (E 4 right, 0 wrong, 26 no answer; QS 4; bare model 0).
7. First results: TO_FILL_CAUSAL_CONSTRAINED row now reads "no separate result recorded in this release".
8. First results: TO_FILL_CAUSAL_FIX1 row filled with E 12 of 60 (CLadder) and 12 of 60 (Corr2Cause), QS 20 and 13; cloud "not measured".
9. Paragraph under the table: added the later blind reading (C3, C2, before the fix, cloud, bare), reader drift, the planned paired reading, the 12 to 17 point cloud gap against the 10-point line, and the "graph withheld" CLadder note.
10. "The rerun C2 is TO_FILL_C2." became "The reruns C2 and C3 did not pass their pass lines either and are reported as they are."
11. Fine-tuned models: TO_FILL_LORA_RERUN became "A valid reading inside Shimmer is not measured in this release."

docs/release/drafts/README_UPDATE_DRAFT.md
12. Title and section 1 status: version names changed as in lines 1 and 2; release note path now points to RELEASE_NOTE_v0.9-preview_TEXT.md.
13. Section 3 table and the sentence under it: same fills as lines 3 to 9.
14. Section 4: same change as line 10.
15. Section 5: same change as line 11.

docs/release/drafts/MEDIUM_ARTICLE_DRAFT_20261203.md
16. Section 1 writer note: AAAI-27 venue replaced with arXiv:2607.26654 (preprint), per the 19:56 citation check in the narrative skeleton.
17. TO_FILL_CHO_CLAIM filled with the paper's quoted sentence (from the narrative skeleton's citation check) and the "complement, not a fix" line.
18. TO_FILL_C2 filled with C2 and C3 figures and C3's lines and guards.
19. TO_FILL_CLADDER filled (background sentence, graph-withheld row, fix1 CLadder).
20. TO_FILL_CORR2CAUSE filled (fix2 on 30 new items; no cloud result on the causal sets).
21. TO_FILL_V1: "The full measurement: it has not run yet; it is the work of the beta."
22. Reading note filled: cloud gap 12 to 17 points against the 10-point line, reader drift, not about unseen documents.
23. TO_FILL_LITERATURE: honest line that the section waits for the Medium step on Seckin's word (D-1343); writer note kept.
24. TO_FILL_DIRECTION_EVIDENCE: "Not measured in this release."
25. Slot list at the end replaced by one line saying which slots were filled.

docs/release/drafts/LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md
26. TO_FILL_CHO_CLAIM filled; "AAAI-27" became "arXiv preprint 2026".
27. Evidence paragraph slots (C2, CLADDER, CORR2CAUSE, V1) filled in one short paragraph; "v1.0 measurement" became "the beta".
28. Slot list replaced by one line; note that the character count must be taken again.

docs/release/drafts/NARRATIVE_SKELETON_20261203.md
29. Item 4: "the full v1.0 measurement" became "the full beta measurement".

New files (old D-1318 drafts left unchanged as record)
30. RELEASE_NOTE_v0.9-preview_TEXT.md: research-preview version of RELEASE_NOTE_v1.0-beta_TEXT.md, with all results above, ContraDoc n41 note, spend, and forward names moved (v1.0 to beta, v1.1 to 1.0).
31. PREVIEW_SUMMARY.md: research-preview version of BETA_SUMMARY_DRAFT.md.
32. ISSUE_333_CLOSING_COMMENT_PREVIEW.md: research-preview version of the #333 comment.
33. ISSUE_341_CLOSING_COMMENT_PREVIEW.md: research-preview version of the #341 comment, with a line on the D-1374 version names.

Fixes after the Sonnet check (4 December 2026)
34. README.md knowledge-graph paragraph: "In the beta, a graph ..." became "In a development measurement, a graph ..."; "Version 1.0 plans" became "The beta plans".
35. README.md status line: the tag is now described as the public export of the code gated at 935d6673.
36. RELEASE_NOTE_v0.9-preview_TEXT.md and PREVIEW_SUMMARY.md: ContraDoc "found why" and "traced to" became "points to the likely cause"; the fix is "built but not yet measured, a beta item".
37. RELEASE_NOTE_v0.9-preview_TEXT.md: every CONFIRM slot replaced (tag at the public export commit of 4 December 2026, internal tag v1.0-beta (1.0.0b1) kept private as record, keyless mode, the measurement group, #308 milestone not rechecked, citation 0.9.0); status line dated 4 December 2026.
38. PREVIEW_SUMMARY.md: CONFIRM replaced; dates now read code freeze 3 December, text filled 4 December 2026.
39. ISSUE_333_CLOSING_COMMENT_PREVIEW.md: CONFIRM replaced with the version, tag and private-tag facts; filled date added.
40. ISSUE_341_CLOSING_COMMENT_PREVIEW.md: every TO_FILL replaced with what is known (Sonnet accuracy check of 4 December, no language check recorded, fix counts not recorded, channels still with the operator) and a closing line.

## Unsure, for Seckin (not changed, or changed with a question)

- VERSION and CITATION.cff still read 1.0.0b1 and the local tag is v1.0-beta; no v0.9-preview tag exists yet. README now says 0.9.0 and v0.9-preview: the files and the tag must follow, or the README line goes back.
- Is the preview tag on the same commit 935d6673? README keeps that commit.
- C3's commit id is not in the records I read; the C3 rows say "new Shimmer C3" without a commit.
- Is the "constrained decoding" step (D-1325) the same as fix2? I kept them apart and wrote "no separate result recorded" for the constrained row.
- 1 December rule (no weak figures on public pages): the C2, C3 and causal figures are weak by most readings. They are filled because the task said to fill every slot; Medium and LinkedIn may drop those lines instead.
- The LinkedIn and Medium opening sentence still says trained values "can weaken under pressure"; the citation check says the paper does not claim that in general. Not reworded (it would be a rewrite).
- The section or table of the Cho et al. quote is not known; a bracket note asks for it.
- "Weak beta figures" in the narrative, Medium and LinkedIn headers: probably means the release now called the preview; left as it is.
- README line about the review desk being "built for v1.0-alpha": a historic name, left.
- README Status line keeps "636 checks ... 63 minutes": the gate was on the old tag's commit; still true if the commit is the same.
- ContraDoc n41 (6, 6, 8) and the sentence-splitter finding are in the release note and summary only, not in README (no row there for n41).
- The README blind-reading sentence for C1 (25, 5, 16, 13, 4) is from the 17:25 reading; the 21:21 re-read gave other counts. Both are now shown, but the paragraph mixes readings.
- MEDIUM_LITERATURE_20261203.md exists; writing it into Medium was left for the Medium step.
- RELEASE_NOTE_v1.0-beta_DRAFT.md (the older bracket draft) was not updated.
