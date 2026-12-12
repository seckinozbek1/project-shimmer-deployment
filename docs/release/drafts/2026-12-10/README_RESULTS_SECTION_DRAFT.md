<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1403, D-1418; checker findings applied). Not published, not pushed.
Two changes to README.md:
(A) In the paragraph "What 'Shimmer' means from 2 December 2026" (lines 21 to 28), the sentence on lines 24 to 26
    "On those sets it is at the bare model's level, not shown above it, and part of its answers are the bare model's."
    becomes the sentence under "Replacement for lines 24 to 26" below, so the opening agrees with the results.
(B) Lines 30 to 83 (from "**Status:" to the end of "First results") become the text under "Replacement for lines 30
    to 83". Everything else in README.md stays. The details linked to are in RESULTS_DEVELOPMENT_SECTION_DRAFT.md (a
    new section for docs/RESULTS.md); the two go out together or not at all.
Sources for every figure: SOURCES.md. This comment block and the two "Replacement" headings are removed before use.
-->

### Replacement for lines 24 to 26

On those sets it is close to the bare model and not shown above it, except on SciTab, where it is slightly above;
part of its answers are the bare model's.

### Replacement for lines 30 to 83

**Status: research preview, version 0.9.0 (3 December 2026), tag `v0.9-preview`.** It is a freeze of the code, not a
release that met its targets. The beta comes next and runs the final tests; 1.0 follows. The earlier freeze
v1.0-alpha (22 November 2026, named under an older scheme) is kept as the tag `v1.0-alpha-freeze-f`. The full code
check ran on commit `935d6673` (636 checks: 619 passed, 6 skipped, the 11 known failures); the public snapshot was
exported later and differs from it in 105 files, 10 of them code, configuration or version files.

## First results

No figure here is a final result: the final tests have not been run. Each figure names its Shimmer version, and
figures from different versions are never combined or compared. The bare model is the open model Shimmer builds on,
asked directly; the cloud model is a large Claude model. Both are references, not Shimmer. Sources and conditions:
[docs/RESULTS.md](docs/RESULTS.md).

### On items not used before

| Task | Items | Shimmer version | Shimmer | Bare model | Cloud model |
|---|---|---|---|---|---|
| Negotiation: conflict (M1) | 40 synthetic, 3 Dec | quote-checked, before the fix, `87541262` | 0.643 | 0.480 | 0.923 |
| Negotiation: advice matches the next round (M4) | same | same | 0.462 | 0.404 | 0.532 |
| Negotiation: open point (M10) | same | same | 0.322 | 0.332 | 0.518 |
| Contradictions (ContraDoc) | 14 documents, 3 Dec | quote-checked new Shimmer, `35ecbe91` | 6 right | 6 right | 8 right |
| Contradictions (ContraDoc) | 8 documents, 21 Nov | plain, alpha `f1d58f93` | 7 right (0.875) | not reported | not run |
| Table claims (SciTab) | 15 claims, 21 Nov | plain, alpha `f1d58f93` | 11 of 15 (0.733, unanswered counted as wrong) | not reported | not run |
| Negotiation: conflict | 31 synthetic, 21 Nov | plain, alpha `f1d58f93` | 0.955 | no figure | not reported |
| Negotiation: open point / stance | 20 of those | plain, alpha `f1d58f93` | 0.407 / 0.330 | no figure | 0.381 / 0.295 |

- **40 negotiation items.** Claude models wrote and labelled them, and the cloud model is Claude too, so its lead may
  be inflated. Shimmer minus the bare model (95 percent range): M1 +0.163 (0.101 to 0.224), M4 +0.058 (0.007 to
  0.124), M10 -0.010 (-0.036 to 0.002). Most of the M1 gain comes from a scoring step applied to Shimmer only; with
  it on every arm the gain is +0.017 (-0.021 to 0.055). M4 and M10 measure prediction of the next round, not advice
  quality. On 13 to 16 percent of rows Shimmer's answer is the bare model's. The pre-registered reading is "indicator
  only", and the code check at that commit failed 4 checks beyond the known 11.
- **14 ContraDoc documents.** No difference was shown between any two arms. Always giving the most common answer
  would score 13 of 14, above every arm. "New Shimmer" here carries the ContraDoc fixes of 3 December.
- **21 November.** ContraDoc is not distinguishable from chance (p 0.249); answering "no contradiction" every time
  scores 0.75 on this set. SciTab: 11 of the 13 answered claims were right (0.846), read a second time after a fault
  in the code that reads answers was fixed; the coverage rule was then loosened for this set, after the result was
  seen. The bare model left 120 of 197 negotiation proposals unanswered, so it got no figure under the rule then in
  force. Open point and stance cannot be told from chance.
- **How Shimmer was chosen.** The quote-checked system was selected on three sets after their results were seen, so
  they do not confirm it. On ContraDoc (60 documents) it equals the bare model. On SEM-TAB (409 statements) it is
  close to the bare model, not shown above it (+1.02 points, range -0.55 to 2.60). On SciTab (118 claims) it is
  slightly above (two-class macro-F1 0.763 against 0.743, +1.99 points, range 0.09 to 5.28).

### Development results

Each fix was chosen after earlier results were seen; some steps ran on new items, but none is confirmatory. Details:
[docs/RESULTS.md](docs/RESULTS.md#development-results-december-2026).

**Negotiation advice (dev36, 26 items).** These runs switch on advisor features that are off as shipped: a position
block per proposal, red lines as a hard rule and, in C1 to C3, one strategy line with linked reasons.

| Arm | Conflict (scored alike for every arm) | Follows own position | Cites own position | Its pass line |
|---|---|---|---|---|
| Before the coherence fixes, `814ce7f8` | 0.617 | 0.625 | 0.392 | none set |
| C1, `8b0e1adb` | 0.575 | 0.575 | 0.717 | not met |
| C2, `ce57a0e1` | 0.558 | 0.583 | 0.683 | not met (5 of 8 lines failed) |
| C3, `12166d2b` | 0.558 | 0.558 | 0.733 | not met (logic, reasonable rationale) |
| Bare model | 0.350 | 0.500 | 0.283 | reference |
| Cloud model | 0.783 | 0.792 | 0.833 | reference |

"Cites own position" is the share of proposals where the party holds a position and the advice cites it. C2 and C3,
the latest versions, are 10 to 23 points behind the cloud model. The project's target is to be no more than 10 points
behind; only C3's "cites own position" meets it.

Blind readers judged each answer on five criteria: (a) one coherent piece of advice, (b) logical, (c) strategic, (d)
right source, (e) reasonable rationale. The single-answer readings of 3 December drifted by up to 24 of 26 between
readings of the same answers. A paired reading on 10 December showed every pair of answers side by side. It is a
development row beside the old readings, relative only, and cannot turn a missed pass line into a pass. The arms ran
under different prompts. Its readers are Claude Opus, the same family as the cloud model, and may favour it.

| Paired reading: score against the other five arms (0.5 = even) | Cloud | C3 | C1 | C2 | Before the fixes | Bare |
|---|---|---|---|---|---|---|
| (a) one coherent piece of advice | 0.82 | 0.65 | 0.62 | 0.43 | 0.27 | 0.22 |
| (e) reasonable rationale | 0.92 | 0.48 | 0.48 | 0.34 | 0.43 | 0.35 |

**Causal questions.** The causal calculator (a model writes out the causal fields, Python computes the answer, and
it declines when it cannot) got 4 of 30 new Corr2Cause items right, none wrong, 26 declined; the bare model got
none. A rationale wording fix was a step back on CLadder (3 right against 7, same 20 items). No cloud model ran on
the causal sets. CLadder with its background sentence is reported on its own and never beside the registered CLadder
result, where the graph is withheld.
