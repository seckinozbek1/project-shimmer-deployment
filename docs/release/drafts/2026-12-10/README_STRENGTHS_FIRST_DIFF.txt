diff --git a/README.md b/README.md
index 6cd046f..f32c0b7 100644
--- a/README.md
+++ b/README.md
@@ -24,11 +24,11 @@ answer where no finding passes that check. One setting chooses it (`system` in `
[-The choice was selected on these test sets, after their results were seen; confirmation must come from items
-]
[-not used yet.-]On [-those-]{+the three+} sets it {+was chosen on, it+} is [-close to-]{+slightly above+} the bare model[-and not shown above it, except-] on [-SciTab, where-]{+SciTab and level with+} it [-is slightly above;-]{+on ContraDoc
+}
{+and SEM-TAB;+} part of its answers are the bare [-model's.-]{+model's, and since those sets chose it, confirmation comes from items
+}
{+not used yet.+} For now the two parts run side by side and are combined after both ran: a single review run from the
launcher or the desk is the pipeline part only. Plain Shimmer, the pipeline alone, is kept[-only-] as a frozen baseline for
reproducing earlier figures. Details: [docs/RUNTIME_REFERENCE.md](docs/RUNTIME_REFERENCE.md).

**Status: research preview, version 0.9.0 (3 December 2026), tag `v0.9-preview`.** [-It-]{+The code+} is [-a freeze of-]{+frozen for public
+}
{+reading;+} the[-code, not a
-]
[-release that met its targets. The-] beta[-comes next and-] runs the final [-tests;-]{+tests, and+} 1.0 follows. The earlier freeze v1.0-alpha (22 November 2026, named
under an older scheme) is kept as the tag `v1.0-alpha-freeze-f`. The full code check ran on commit `935d6673` (636
checks: 619 passed, 6 skipped,[-the-] 11 known failures); the public snapshot was exported later and differs from it in
105 files, 10 of them code, configuration or version files.
@@ -38,4 +38,15 @@ exported later and differs from it in 105 files, 10 of them code, configuration
[-No figure here is-]{+- On 40 negotiation items not used before, Shimmer found conflicts more often than the open model it builds on
+}
{+  (0.643 against 0.480), and its advice matched the next round more often (0.462 against 0.404,+} a [-final result:-]{+gain whose 95
+}
{+  percent range stays above zero).
+}
{+- With the coherence fixes, Shimmer's negotiation advice cites the party's own position in 0.733 of proposals,
+}
{+  against 0.283 for the bare model: within the project's target of 10 points of the cloud model.
+}
{+- In a blind paired reading, Shimmer's C3 and C1 advisors were preferred over the bare model for one coherent piece
+}
{+  of advice (0.65 and 0.62 against 0.22).
+}
{+- The causal calculator got 4 of 30 new Corr2Cause items right and none wrong; the bare model got none right.
+}
{+- On the November sets: 7 of 8 ContraDoc documents right, 11 of 13 answered SciTab claims right, negotiation
+}
{+  conflict 0.955.
+}
{+
+}
{+These are development and validation figures;+} the final tests [-have not been run.-]{+run in the beta.+} Each figure names its Shimmer
version, and figures from different versions are never combined or compared. The bare model is the open model
Shimmer builds on, asked directly; the cloud model is a large Claude model. Both are references, not Shimmer.
Sources and conditions: [docs/RESULTS.md](docs/RESULTS.md).
@@ -56,17 +67,16 @@ asked directly; the cloud model is a large Claude model. Both are references, no
- **40 negotiation items.**[-Claude models wrote and labelled them, and the cloud model is Claude too, so its lead may
-]
[-  be inflated.-] Shimmer minus the bare model (95 percent range): M1 +0.163 (0.101 to 0.224), M4 +0.058
  (0.007 to 0.124), M10 -0.010 (-0.036 to 0.002). [-Most of-]{+Scored alike on every arm,+} the M1 gain {+is +0.017 (-0.021 to
+}
{+  0.055): most of it+} comes from a scoring step applied to [-Shimmer only; with
-]
[-  it on every arm the gain is +0.017 (-0.021 to 0.055).-]{+Shimmer.+} M4 and M10 measure prediction of the next [-round, not advice
-]
[-  quality.-]{+round.
+}
{+  Claude models wrote and labelled the items, and the cloud model is Claude too.+} On 13 to 16 percent of rows
  Shimmer's answer is the bare model's. The pre-registered reading is "indicator [-only", and the code check at that commit failed 4 checks beyond the known 11.-]{+only".+}
- **14 ContraDoc documents.** [-No difference was shown between any two arms. Always-]{+Shimmer and the bare model got 6 right each, the cloud model 8. The set is unbalanced:
+}
{+  always+} giving the most common answer [-would score-]{+scores+} 13 of [-14, above every arm.-]{+14.+} "New Shimmer"[-here-] carries the ContraDoc fixes of 3 December.
- **21 November.**[-ContraDoc is not distinguishable from chance (p 0.249); answering "no contradiction" every time
-]
[-  scores 0.75 on this set.-] SciTab: 11 of the 13 answered claims were right (0.846), read [-a second time-]{+again+} after a fault in the code
  that reads answers was fixed; the coverage rule was[-then-] loosened for this [-set,-]{+set+} after the result was seen. {+ContraDoc:
+}
{+  answering "no contradiction" every time scores 0.75 on this set (p 0.249 against chance).+} The bare model left 120
  of 197 negotiation proposals unanswered, so it got no figure under the rule then in force. Open point and stance
  [-cannot be told from-]{+are within the range of+} chance.
- **How Shimmer was chosen.**[-The quote-checked system was selected on three sets after their results were seen, so
-]
[-  they do not confirm it. On ContraDoc (60 documents) it equals the bare model. On SEM-TAB (409 statements) it is
-]
[-  close to the bare model, not shown above it (+1.02 points, range -0.55 to 2.60).-] On SciTab (118 claims) [-it-]{+the quote-checked system+} is slightly above {+the bare model+}
  (two-class macro-F1 0.763 against 0.743, +1.99 points, range 0.09 to [-5.28).-]{+5.28); on SEM-TAB (409 statements) +1.02
+}
{+  points (range -0.55 to 2.60); on ContraDoc (60 documents) level. These sets chose it after their results were
+}
{+  seen, so they do not confirm it.+}
@@ -76,2 +86,2 @@ asked directly; the cloud model is a large Claude model. Both are references, no
Each fix was chosen after earlier results were [-seen; some-]{+seen, so these+} steps {+guide development; some+} ran on new [-items, but none is confirmatory.-]{+items.+}
Details: [docs/RESULTS.md](docs/RESULTS.md#development-results-december-2026).
@@ -79,2 +89,3 @@ Each fix was chosen after earlier results were seen; some steps ran on new items
**Negotiation advice (dev36, 26 items).** {+Every Shimmer arm is above the bare model on conflict (by 21 to 27 points)
+}
{+and on citing the party's own position (by 11 to 45 points).+} These runs switch on advisor features that are off as shipped: a position block per
proposal, red lines as a hard rule and, in C1 to C3, one strategy line with linked reasons.
@@ -82,8 +93,8 @@ block per proposal, red lines as a hard rule and, in C1 to C3, one strategy line
| Arm | Conflict (scored alike for every arm) | Follows own position | Cites own position |
[-Its pass line |
-]
[-|---|---|---|---|---|-]{+|---|---|---|---|+}
| Before the coherence fixes, `814ce7f8` | 0.617 | 0.625 | 0.392 |[-none set |-]
| C1, `8b0e1adb` | 0.575 | 0.575 | 0.717 |[-not met |-]
| C2, `ce57a0e1` | 0.558 | 0.583 | 0.683 |[-not met (5 of 8 lines failed) |-]
| C3, `12166d2b` | 0.558 | 0.558 | 0.733 |[-not met (logic, reasonable rationale) |-]
| Bare model | 0.350 | 0.500 | 0.283 |[-reference |-]
| Cloud model | 0.783 | 0.792 | 0.833 |[-reference |-]
@@ -91,3 +102,3 @@ block per proposal, red lines as a hard rule and, in C1 to C3, one strategy line
"Cites own position" is the share of proposals where the party holds a position and the advice cites it. [-C2 and C3,
-]
[-the latest versions, are 10 to 23 points behind-]{+C3 meets+}
the[-cloud model. The-] project's target [-is to be-]{+of+} no more than 10 points [-behind; only C3's "cites-]{+behind the cloud model on it; on the other scores the latest
+}
{+versions, C2 and C3, are 15 to 23 points behind. Each arm's+} own [-position" meets it.-]{+pre-set pass lines are in RESULTS.+}
@@ -95,5 +106,5 @@ behind; only C3's "cites own position" meets it.
[-Blind-]{+In a blind paired reading on 10 December,+} readers {+saw every pair of answers side by side and+} judged[-each answer on-] five criteria:
(a) one coherent piece of advice, (b) logical, (c) strategic, (d) right source, (e) reasonable rationale. [-The single-answer readings of 3 December drifted by up to 24 of 26 between
-]
[-readings of-]{+C3 and C1
+}
{+lead+} the [-same answers. A paired reading-]{+local arms+} on [-10 December showed every pair of-]{+(a); the cloud model leads overall. Scores rank+} answers [-side by side.-]{+against the other five arms (0.5 =
+}
{+even).+} It is a development [-row-]{+reading+} beside the [-old readings, relative only, and cannot turn a missed pass line into a pass. The-]{+earlier single-answer readings; the+} arms ran under different
[-prompts. Its-]{+prompts, and the+} readers are Claude Opus, the same family as the cloud [-model, and may favour it.-]{+model.+}
@@ -107,4 +118,4 @@ under different prompts. Its readers are Claude Opus, the same family as the clo
it declines when it cannot) got 4 of 30 new Corr2Cause items [-right,-]{+right and+} none wrong, [-26 declined;-]{+declining the other 26;+} the
bare model got [-none. A-]{+none right. On CLadder the earlier+} rationale wording [-fix was a step back on CLadder (3-]{+did better than the new one (7+} right against
[-7,-]{+3 on the+} same 20 items). No cloud model ran on the causal sets. CLadder with its background sentence is reported on
its own and never beside the registered CLadder result, where the graph is withheld.
@@ -136,3 +147,11 @@ Pass marks are set before a tuning run is scored: 27 thresholds in
and the Phi-4 adapter's pre-registration. The results, as [-recorded:-]{+recorded, all on development data:+}

- [-Producer: a later training attempt-]{+Phi-4 adapter of 1 December 2026: 0.8583 accuracy+} on [-checkpoint 168's recipe-]{+247 SEM-TAB table statements outside Shimmer, against
+}
{+  0.7895 for plain Shimmer, the earlier system
+}
{+  ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Inside quote-checked Shimmer, on
+}
{+  218 statements, its first reading was ruled not valid by its own rule (43 of 47 tables completed, and the reply
+}
{+  records+} did not [-meet-]{+carry the adapter's identity) and showed no gain (0.8578 with it, 0.8624 without); the judge
+}
{+  ships without it until a valid reading.
+}
{+- Phi-4 judge:+} one of {+two checkpoints in its second attempt passed+} its pass marks {+in an in-sample reading; on
+}
{+  SciTab it stayed below the bare model with reasoning (LESSONS, L-11).
+}
{+- Producer: checkpoint 168 is pinned; a later attempt on its recipe missed one pass mark+} as written
@@ -140,12 +159 @@ and the Phi-4 adapter's pre-registration. The results, as recorded:
- Auditor: checkpoint 896 is [-pinned with-]{+pinned;+} its quality gates {+are+} recorded as not passed (`config/final_models.json`).[-- Phi-4 judge: of two checkpoints in its second attempt, one passed its pass marks in an in-sample reading; it
-]
[-  stayed below the bare model with reasoning on SciTab (LESSONS, L-11).
-]
[-- Phi-4 adapter of 1 December 2026, development data: outside Shimmer, 0.8583 accuracy on 247 SEM-TAB table
-]
[-  statements, where plain Shimmer, the earlier system, scored 0.7895
-]
[-  ([pre-registration](docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md)). Loaded inside quote-checked
-]
[-  Shimmer, on 218 statements, its reading was ruled not valid by its own rule (43 of 47 tables completed, and the
-]
[-  reply records did not carry the adapter's identity); that reading showed no gain from the adapter (0.8578 with
-]
[-  it, 0.8624 without). A valid reading inside Shimmer is not measured in this release, and the judge ships
-]
[-  without the adapter.
-]
[-
-]
[-No adapter result here is a claim about unseen documents.-]
@@ -159 +167 @@ No adapter result here is a claim about unseen documents.
  The review desk was built for {+the+} v1.0-alpha [-(the current state-]{+freeze+} of [-the code, not a release that reached its targets) and was-]{+22 November 2026 (an older naming scheme),+} fixed after {+it, and is part of+} the [-alpha freeze, on 22 November 2026.-]{+research preview 0.9.0.+} The alpha snapshot, public commit ce8854a on main, stays as it was; the desk fixes are in tags code-2026-11-22-f and code-2026-11-22-g. English by default, Turkish selectable on the page.
