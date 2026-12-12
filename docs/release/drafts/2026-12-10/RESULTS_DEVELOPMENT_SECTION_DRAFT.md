<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1393; checker findings applied). Two changes to docs/RESULTS.md, made
in the same push as README_RESULTS_SECTION_DRAFT.md or not at all:
(A) Release name: line 3 "the final negotiation measurement of the beta" becomes "the negotiation measurement on items
    not used before", and the line 14 heading becomes the heading under "Replacement for line 14" below.
(B) A new section, placed after that section, under "New section". It holds the details the README links to (anchor
    #development-results-december-2026), so the figures that leave the README stay public here.
Sources: SOURCES.md. This comment block and the two "Replacement" or "New section" labels are removed before use.
-->

### Replacement for line 14

## Negotiation measurement on items not used before (research preview, 3 December 2026)

### New section

## Development results (December 2026)

Each fix was chosen after earlier results were seen. Some steps ran on new items, but none is confirmatory. Each
figure names its version; versions are never compared in one figure.

### Negotiation advice, dev36 (26 items)

The runs switch on advisor features that are off as shipped. Before the coherence fixes: `814ce7f8`. C1 `8b0e1adb`
adds one strategy line with linked reasons; C2 `ce57a0e1` changes its instructions; C3 `12166d2b` adds a wording fix
from a cause study. Automatic scores: conflict, scored the same way for every arm; follows own position (the advice
follows the party's own position); cites own position (the share of proposals where the party holds a position and
the advice cites it); no advice.

| Arm | Conflict | Follows own position | Cites own position | Other |
|---|---|---|---|---|
| Before the coherence fixes | 0.617 | 0.625 | 0.392 | no advice 0.171 |
| C1 | 0.575 | 0.575 | 0.717 | no advice 0.177; development bar not met |
| C2 | 0.558 | 0.583 | 0.683 | pass line asked cites own position at least 0.70 |
| C3 | 0.558 | 0.558 | 0.733 | guards held: no red-line accepts, cites own position above 0.65 |
| Bare model | 0.350 | 0.500 | 0.283 | reference |
| Cloud model | 0.783 | 0.792 | 0.833 | reference |

C2 failed 5 of its 8 pass lines: the four reader lines on strategy, logic, source and reasonable rationale, and
cites own position at least 0.70. C3 failed its reader lines for logic (at least 9) and reasonable rationale (at
least 6). The project's target is to be no more than 10 points behind the cloud model; of C2 and C3, only C3's cites
own position meets it.

**Replay with unsupported entries kept** (code tree `cb099ebd`). Scoring the stored C1 and C2 answers again, keeping
unsupported advice entries marked instead of dropping them, gives C2 0.692, 0.717, 0.833 and C1 0.717, 0.717, 0.917.
The dropped replay reproduces the stored scores exactly, and no red-line violation appears. It changes the scoring,
not the advice, makes no new model call and was chosen on these items: its own pass line held, but it is not a
result against any earlier pass line.

### Blind readings of dev36

Readers judged each answer on five criteria: (a) one coherent piece of advice, (b) logical, (c) strategic, (d) right
source, (e) reasonable rationale.

**Single-answer readings, 3 December.** Two blind Opus readers and a third on disagreements, majority of three, yes
counts of 26 in the order (a) to (e). Each column is one reading of the same stored answers; "not read" means that
reading left the arm or criterion out.

| Arm | First reading | Second reading | Third reading |
|---|---|---|---|
| C3 | not read | not read | 26, 4, not read, 11, 4 |
| C2 | not read | 24, 3, 2, 9, 2 | 23, 5, not read, 9, 4 |
| C1 | 25, 5, 16, 13, 4 | 26, 4, 5, 12, 3 | not read |
| Before the coherence fixes | 0, 13, 0, 19, 6 | 24, 9, 0, 9, 6 | 12, 10, not read, 19, 6 |
| Bare model | 0, 9, 0, 9, 4 | 23, 6, 0, 6, 4 | not read |
| Cloud model | 0, 23, 9, 20, 12 | 24, 22, 0, 15, 12 | not read |

The readers drifted a lot on the same answers: coherence from 0 to 23 or 24 for three arms between the first and
second readings, C1's strategy 16 to 5, and the before-fix arm's source 19 to 9 and back to 19. These counts are weak.

**Paired reading, 10 December.** Two blind Opus readers saw every pair of the six arms' answers side by side (15 pairs
on each of 26 items, 390 pairs) and chose the better answer on each criterion, or a tie; a third reader settled 116
disputed pairs. An arm's score is its average against the other five arms: 1 for a win, 0.5 for a tie, 0 for a loss.

| Criterion | Cloud | C3 | C1 | C2 | Before the fixes | Bare |
|---|---|---|---|---|---|---|
| (a) one coherent piece of advice | 0.82 (0.70 to 0.91) | 0.65 | 0.62 | 0.43 | 0.27 | 0.22 |
| (e) reasonable rationale | 0.92 (0.81 to 1.00) | 0.48 | 0.48 | 0.34 | 0.43 | 0.35 |

On (b), (c) and (d) the cloud model scored 0.88 to 0.93 and the local arms 0.27 to 0.64; the local arms' ranges
overlap one another. The readers agreed well (kappa 0.80 to 0.87), the two readers' arm scores differed by at most
0.09, and fewer than 4 percent of final verdicts were ties. The reading's own stability lines held on (e).

How to read it: it is a development row beside the single-answer readings, never a registered measure. It is
relative only: it ranks answers against each other and does not give the share of answers that meet a criterion. It
cannot turn a missed pass line into a pass. The arms ran under different prompts. The readers are the same model
family as the cloud model and may favour it. Unparsed replies were shown as one line (bare model 1, cloud 2).

### Causal questions

Causal calculator (E: a model writes out the causal fields, Python computes the answer, and it declines when it
cannot), quote-checked Shimmer (QS) and the bare model (B1). No cloud model ran on the causal sets.

| Step | Items | E | QS | B1 |
|---|---|---|---|---|
| Fields fix | CLadder 60 / Corr2Cause 60 (10 of 120 prompts did not run) | 12 / 12 right; interim form faults 16 of 25 CLadder, 14 of 24 Corr2Cause | 20 / 13 right | not reported |
| Constrained decoding | smoke check, 10 prompts | check failed (3 of 5 CLadder answers in the wrong form); not run further | none | none |
| Fix2 | Corr2Cause, 30 new items | 4 right, 0 wrong, 26 declined (0.133) | 4 right | 0 right (no answer on 30) |
| Rationale wording | CLadder, the same 20 items as the fields fix | 3 right, 3 wrong, 14 declined (fields fix on these items: 7 right, 1 wrong, 10 declined, 2 no reply) | 5 right | 3 right |
| Rationale wording | Corr2Cause, 20 items | 5 right, 2 wrong, 11 declined, 2 calls never ran (counted wrong) | 5 right | 0 right (no answer on 20) |

**Reasonable rationale.** After the wording fix, readers judged 2 of 6 CLadder answers reasonable (target 0.70) and 7
of 14 declines (target 0.60); on Corr2Cause 0 of 7 answers and 0 of 13 declines; the bare model's 35 declines, none.
Before the fix, on the same CLadder items, 7 of 8 answers were reasonable. Every sentence the calculator's Python
wrote was true after the fix (1 untrue before). The two main readers ran at a lower effort setting than the third.

**CLadder with background.** With the dataset's background sentence added to each CLadder input, the calculator's
smoke check failed, so only the bare model ran: 26 of 144 right (0.181), no answer on 106. This is its own result;
the registered CLadder result, where the graph is withheld, is never set beside it.

A planned two-by-two test (rationale on or off, a named decline path on or off) was not run: the code has no
model-side decline path to switch, so it needs a code change first.

### Contradictions, sentence splitting

On the 2 of the 14 new ContraDoc documents that the cloud model got right and Shimmer missed, two sentences had been
left joined, so the conflicting statements were never compared. A ready-made splitter (pySBD 0.3.4) did worse on
these texts (19 of 20 documents regressed). A fix to Shimmer's own rule ran on 6 new documents, before and after. All
12 runs were clean and the fix made 10 cuts at a missing space, against 9 before. There is no success figure, because
the bare-model pass the pre-registered reading needs was not run.
