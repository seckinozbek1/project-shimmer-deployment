<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1403, D-1393; checker findings applied). Not published, not pushed.
Replaces docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md as the current text of the research preview note.
Sources: SOURCES.md. This comment block is removed before use.
-->

# Shimmer research preview 0.9.0

Release date: 3 December 2026. Package version 0.9.0, tag `v0.9-preview` (pushed 4 December 2026, tag commit
`c1e6723c`).

The research preview is a freeze of the code, not a release that met its targets. The beta comes next and runs the
final tests; 1.0 follows. It succeeds v1.0-alpha (22 November 2026), a freeze named under an older scheme.

The full code check ran on commit `935d6673`: 636 checks, 619 passed, 6 skipped and the 11 known failures. The public
snapshot was exported from a later commit and differs from `935d6673` in 105 files, 10 of them code, configuration or
version files.

## What is in this release

**Which Shimmer.** From 2 December 2026, Shimmer is the quote-checked system: the review pipeline, a Python check
that each finding's quotes appear word for word in the document, and the bare model's answer where no finding passes.
One setting chooses it (`system` in `config/shimmer_system.json`). For now the two parts are combined after both have
run; a single review run is the pipeline part only. Plain Shimmer (commit `e9cccd28`) is kept as a frozen baseline.

**Built and off as shipped**, measured only in development: the advisor's position block per proposal, red lines as
a hard rule, a check that reasons and quotes rest on the right party and proposal, and the coherent-advice variant
(one strategy line with linked reasons).

**Also in this release.**
- Assembled advice: one document per item from a saved answer, each part marked by who supplied it.
- Red lines given by the operator, used with red lines read from the document (#278, #335); flags for legally
  significant changes between source and proposed text (#309).
- A Turkish guide and desk (#337); the desk on a laptop without the local model (#334); six desk faults fixed (#338).
  Keyless local mode is for trial on one computer only; the access key and credentials come in 1.0 (#340).
- New validation, pilot and test sets (#319), with targets written before results (#329).

**Rules added on 2 and 3 December 2026.** Every arm gets a figure, with unanswered items counted as wrong. Two
independent blind readers judge whether answers make sense and whether their reasons are sound. A smoke check runs
before every paid run (its tool is not in the tagged code).

## Measured results

Every figure names its version; figures from different versions are never compared. None is a final result. Full
tables and caveats: the README and docs/RESULTS.md.

| What | Items | Version | Shimmer | Bare model | Cloud model |
|---|---|---|---|---|---|
| Negotiation, advice matches the next round (M4) | 40 not used before | quote-checked, before the fix, `87541262` | 0.462 | 0.404 | 0.532 |
| Negotiation, conflict (M1) | same | same | 0.643 | 0.480 | 0.923 |
| Negotiation, open point (M10) | same | same | 0.322 | 0.332 | 0.518 |
| Contradictions (ContraDoc) | 14 new documents | quote-checked new Shimmer, `35ecbe91` | 6 right | 6 right | 8 right |
| dev36 C3: conflict / follows own position / cites own position | 26 development items | `12166d2b` | 0.558 / 0.558 / 0.733 | 0.350 / 0.500 / 0.283 | 0.783 / 0.792 / 0.833 |
| dev36 C2, same scores | same | `ce57a0e1` | 0.558 / 0.583 / 0.683 | same | same |
| Causal, Corr2Cause (development step) | 30 new items | causal calculator, fix2 | 4 right, 0 wrong, 26 declined (quote-checked: 4 right) | 0 right (no answer on 30) | not run |

What to keep in mind:
- **40 items.** Synthetic, written and labelled by Claude models; the cloud model is Claude too. Most of the M1 gain
  comes from a scoring step applied to Shimmer only (+0.017 with it on every arm). M4 gain +0.058 (95 percent range
  0.007 to 0.124). On 13 to 16 percent of rows Shimmer's answer is the bare model's. Pre-registered reading: "indicator
  only". They ran on commit `87541262`, not the release commit; the code check there failed 4 checks beyond the
  known 11.
- **ContraDoc.** No difference was shown; always giving the most common answer would score 13 of 14. On the 2
  documents the cloud model got right and Shimmer missed, two sentences had been left joined. A splitting fix ran on 6
  new documents, all clean, but has no success figure: the bare-model pass its reading needs was not run.
- **dev36.** Conflict is scored alike for every arm; "cites own position" is the share of proposals where the party
  holds a position and the advice cites it. Each fix was chosen after earlier results on these items were seen, with
  the off-as-shipped features switched on. C1, C2 and C3 all missed their pass lines (C2 failed 5 of 8; C3 its logic
  and reasonable-rationale lines). C2 and C3 are 10 to 23 points behind the cloud model; the target is no more than 10,
  and only C3's "cites own position" meets it. A replay keeping unsupported entries, marked, scores higher but is not a
  pass-line result.
- **Causal.** Each step is a development step, its fix chosen after earlier results were seen. The rationale wording
  fix was a step back on CLadder (3 right against 7, same 20 items). With CLadder's background sentence added, only the
  bare model ran: 26 of 144 right, no answer on 106; this is never set beside the registered CLadder result, where the
  graph is withheld. A constrained-decoding smoke check failed, so that step stopped.

## Readings added after the release (9 and 10 December 2026)

Both read answers already stored; no model was run again.
- **Causal rationales.** After the wording fix, readers found a reasonable rationale in 2 of 6 CLadder answers
  (before it, 7 of 8) and in none of 20 Corr2Cause outputs.
- **Paired reading of dev36.** Two blind readers compared every pair of the six arms' answers. Scored against the
  other five arms (0.5 = even), the cloud model was preferred most often on every criterion (one coherent piece of
  advice 0.82, reasonable rationale 0.92); the local arms scored 0.22 to 0.65 and 0.34 to 0.48. A development row,
  relative only; it cannot turn a missed pass line into a pass. The arms ran under different prompts. The readers are
  Claude Opus, like the cloud model, and may favour it.

## Cost

On a rented A10 GPU (1.29 USD an hour), a dev36 negotiation item cost 0.16 to 0.17 USD of machine time, and 0.6 to
1.1 USD with the Claude role sessions linked to the run (list price; the lead's own sessions are not recorded). A
causal item cost 0.004 to 0.05 USD of machine time, a ContraDoc document 0.17 to 0.23 USD.

## Known limits

Negotiation has been measured on synthetic and public items only, on small sets. Development figures do not show
accuracy on unseen documents. See docs/LIMITATIONS.md.

## Next

- Beta: the full-set and negotiation final tests (#259); larger negotiation sets; a clean install from the README
  alone (#211, #155); a justified-abstention bonus (#352); ablations on small samples (#305); the ContraDoc splitting
  fix with its bare-model pass; a check that each reason is tied to its own output and the item.
- After the beta: re-measuring the cloud and bare models on the same items as Shimmer (#292).
- 1.0: the desk access key, credentials and security (#340); personal data checks, masking and sensitive mode (#313).

## Licence and citation

MIT licence. Cite with CITATION.cff, version 0.9.0.
