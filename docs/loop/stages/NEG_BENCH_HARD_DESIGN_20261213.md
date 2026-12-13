# Our negotiation benchmark, rebuilt hard to break: design draft (G4 of D-1599)

Status: DRAFT, revision 4. First review (Sonnet, NEEDS REVISION, ten points) taken in as revision 2 (D-1613);
final review (Opus, NO-GO, three blocking and seven other points) taken in as revision 3 (D-1614); the Opus review
of revision 3 (NO-GO, three blocking and seven other points, power table confirmed) taken in as revision 4
(D-1618, section 10). Revision 4 has not had its own GO yet. Nothing is frozen, nothing is generated, nothing is run. Written 13 December 2026 by the
lead. Decision records: D-1608, D-1613, D-1614.

**Standing rule this set lives under (Opus blocking point 1).** NEG-SYNTH-A allows synthetic negotiation items for
development, validation and pilots only, never the final test (refuse_synthetic_in_final; the scorer's headline
counts real items only). Every item below is generated, so this set is a **validation benchmark, reported apart
from any final test**, and no figure from it is a final-test claim. Making it a final test needs Seckin's own
decision changing NEG-SYNTH-A for it (a DELTA-level change, with the guard and scorer changes it brings); that is
asked in FOR_SECKIN, not assumed. Where this file says "headline" it means this validation set's main figure.

## 0. Why a rebuild

The negotiation advisor's last power reading (docs/loop/stages/NEG_ADVISOR_POWER.json, set 6a8af3c7, 18 headline
items, 179 proposals, k 3, alpha 0.00625) gave power 0.058 at ICC 0.2 and 0.044 at ICC 0.5: the set could not tell
the system from the bare model even if a real difference existed. Proposals inside one item are strongly
correlated, 59% of proposals were "not stated", and the answer keys came from the same family that wrote the
items. Seckin's goal (G-20261213-0425 item 4) asks for a set that is hard to break: rules written first, no overlap
with training proved by code, a second reader, stated power, a difficulty spread, provenance and license per item,
and a design review before freezing. This file is that design.

## 1. What one item is, and what is scored

- One item = one negotiation case: the parties, their declared positions and red lines, a round of statements,
  and ONE primary question with a closed answer set, decided by the case's own declared facts.
- One item per card (cap 1), so items are independent; the number of cards equals the number of items.
- Question kinds (each item has exactly one primary kind; the mix is fixed in section 5):
  1. **Red-line test**: "Does proposal P cross party A's red line?" answer {yes, no}; gold computed in Python from
     the declared red line and the proposal's declared terms.
  2. **Zone of agreement**: "Is there a deal both parties can accept on issues I?" answer {yes, no}; gold from the
     declared reservation values by arithmetic.
  3. **Best counter**: "Which of these 4 counters keeps A inside its red lines and is most acceptable to B?"
     answer {a, b, c, d}; gold from declared utilities, Python, exactly one correct option by construction.
  4. **Quote-grounded position**: "Which statement shows B's real priority?" answer {a, b, c, d}; options are
     quotes from the round; gold from the generator's declared hidden priority, checked by two readers.
     All four quotes come from the same speaker and the same round (no off-issue or other-party distractor).
- Score: per-item correct or wrong; no answer counts as wrong and is also counted apart (EMPTY-TAG-A). No partial
  credit, no jury, no model judge in scoring. Kinds 1 to 3 are decided by arithmetic, so the key cannot be wrong
  unless the declaration or its rendering is; kind 4 is the only one with a reading judgement.
- Headline: kinds 1 to 3 only, fixed in the pre-registration for this set; kind 4 is reported apart for this set
  and cannot be moved into its headline after results are seen. A later set may put it in, by a new
  pre-registration.

## 2. Pass rules and scoring, written before any run

Written into a pre-registration file and committed (hash recorded) before the first model sees any item:
- Primary measure: accuracy over the headline items, three columns of D-1598 (trained bare model, cloud model,
  Shimmer with the trained model), one session, same settings.
- Comparison family, exactly two paired tests on the same items: column 3 vs column 1 (the pipeline's gain over
  its own bare model) and column 3 vs column 2 (Shimmer against the cloud model). McNemar exact test on item-level
  correct or wrong, two-sided, Holm over these two at family alpha 0.05 (first step 0.025). Column 2 vs 1 and any
  older score are descriptive only, never tested, never in the family. Items are independent (one per card), so no
  cluster correction is needed; a bootstrap 95% interval over items is reported beside.
- Pass rule for "the pipeline helps": McNemar p for column 3 vs column 1 below its Holm line, with column 3 above
  column 1. The design effect (+10 points unless the pilot shows the set can detect less) sizes the set; it is not
  a second condition on the observed gain (Opus blocking point 2: a gain condition on top of the test would cut
  the chance of passing at a true +10 to about one half). The observed gain and its interval are always printed.
  The power script simulates this whole rule, both tests under Holm, so the stated power is the chance of a pass.
  Power at +5 and at +10 is printed in the pre-registration.
- Per-kind and per-difficulty accuracy reported beside, never used to claim a pass.
- A chance baseline per kind (0.5 or 0.25) and a majority-answer baseline are reported; an arm under its chance
  baseline is flagged in the table.

## 3. No overlap with training, proved by code

A new check script (tools/neg_bench_overlap.py, to be built) refuses the freeze unless every test passes:
- The training side is a committed manifest (training_manifest.json: every file used to train or develop any role,
  each with its SHA-256; the manifest's own SHA-256 in the pre-registration). "Every dev set" is replaced by this
  enumerated list.
- Exact and near-duplicate text: 13-word shingles of every item against every manifest unit, where a unit is one
  training card or item (each manifest file declares its split rule), scored by containment (the share of the
  item's shingles found in the unit), not Jaccard against a whole file, which a short item could never reach. The
  cutoff is set from the planted-paraphrase run before any test card is read. Any hit removes the item.
- Paraphrase leakage: an embedding nearest-neighbour check (the pinned bge-m3, cosine cutoff stated in the
  pre-registration from the planted test below) of every item against the manifest's negotiation texts.
- Structural fingerprint: each item's normalised declaration tuple (party count, issue count, positions, red-line
  values, reservation values, numbers rounded by a declared rule) is hashed and must match no training card's
  tuple; a separate numeric signature of the red-line values must also match none. This catches the same card
  under a new id.
- Recall of the check is shown, not assumed: known paraphrases of training items are planted in a fixture and the
  check must catch every one; the cutoffs are fixed from that run, before the test cards exist.
- Generator separation: the test cards use a new seed range and a template family not used for any training or
  development card (both declared in config before generation).
- Generator isolation (as NEG-SYNTH-A check 710): the generator's prompt, metadata and model id never reach the
  readers or the scorer.
- Any word list the script uses (for example a domain vocabulary check) is read from config, never written in code.
- Report: counts and ids only, written beside the freeze record; the script's SHA-256 in the pre-registration.

## 4. The second reader

- Reader model ids are pinned and their family recorded; a reader of the generator's family, or a model trained or
  distilled on the generator's outputs (any of tonight's trained adapters included), is refused.
- Kinds 1 to 3: gold by Python from declarations; the second reader (a different family, blind to the gold and to
  the declaration) answers every item from the case text alone. Because the text is rendered from the declaration,
  this reader catches rendering errors and ambiguous wording, not wrong arithmetic; that is its stated job.
  Disagreement with the gold sends the item to a check of its declaration and rendering, never silently re-keyed.
  Items found wrong are dropped and counted.
- Kind 4: two blind readers (different families, D-1013 pattern) plus the declared gold; an item is kept only when
  both readers agree with the gold. Kappa is reported on all candidates, not only the kept ones; the drop rate is
  reported per difficulty level; a minimum retention per level (stated in the pre-registration) must hold, else
  the level is rebuilt, so the readers cannot quietly leave only easy items. A reader whose agreement with the gold
  on the pilot is below a stated floor is replaced before the test cards are read.
- Seckin audits a seeded random sample (drawn after freezing the candidate pool, before scoring) in the review
  page: 20% of the headline items, pooled over kinds 1 to 3 (at least 60), plus at least 30 kind-4 items so its
  line is reachable (with no disagreement, the exact upper 95% bound is 9.5% at 30 and 4.9% at 60). His
  disagreement rate is reported with its 95% interval per pool; a pool freezes only when its interval's upper end
  is below 15%.

## 5. Size, power and difficulty spread

- Power, recomputed by both reviewers (normal approximation, power 0.80; the exact test needs a little more, so
  these are lower bounds):

  | Discordant share | Gain | n at alpha 0.05 | n at alpha 0.025 |
  |---|---|---|---|
  | 0.30 | +10 | 234 | 283 |
  | 0.30 | +5 | 940 | 1139 |
  | 0.15 | +10 | 116 | 140 |
  | 0.15 | +5 | 469 | 568 |

  With 40 pilot cards the bound on the discordant share is wide, so the floor below holds whatever the pilot says.
- Rule: a committed power script computes power by exact binomial simulation under the Holm line, using the
  pilot's discordant share at its upper 80% bound. The headline size N is the smallest that gives power 0.80 at the
  pre-registered difference; floor 300 headline items (kinds 1 to 3, 100 each), raised, never lowered; candidates
  built at 1.5 times N. If the needed N for +10 exceeds 900, the pass mark is not lowered: the set is built to the
  largest N the budget allows and its power is printed as it is.
- Kind 4: at least 100 items, reported apart.
- Difficulty: three declared levels per kind, 1/3 each, set by structure in Python, never by model results:
  number of parties (2, 3, 4+), number of issues (1, 2 to 3, 4+), and a margin computed per kind by formula
  (kind 1: distance of the proposal's nearest term from the red line, in units of that issue's declared range;
  kind 2: size of the overlap or gap between reservation values over the issue range; kind 3: utility gap between
  the correct counter and the nearest wrong one; kind 4: number of the four quotes that touch the priority issue).
  Each cell (kind x level x structure) is checked for existence and for degenerate cases (for example no 4+ party
  red-line case possible) before generation; an empty cell is declared, not filled by hand.
- Combining rule (Opus point 2): each axis scores 0, 1 or 2 (parties 2 / 3 / 4+; issues 1 / 2 to 3 / 4+; margin
  large / medium / small, cut at the per-kind terciles of the margin over the pilot cards, fixed before test
  generation); the sum 0 to 1 is level 1, 2 to 3 level 2, 4 to 6 level 3. The generator draws to fill each level
  to 1/3 per kind. The rule and the cut points go into the pre-registration.
- After the pilot, a level whose bare-model accuracy is above 95% or whose arms are all at chance is reported and
  its generator settings changed before freezing (pilot cards only); the changed settings are committed and hashed
  before any test card is generated. This is the one declared use of a model result in building the set.
- Party structure spread: the NEG-STRUCTURE-A names and function (two_singles, teams, one_vs_coalition,
  three_or_more, computed by score_neg_advisor.structure_of), reported per structure, refused on one.

## 6. Provenance and license per item

Each item carries: source card id and seed, generator model id and date, generator prompt SHA-256, the build
script's commit, the declarations it was keyed from, the SHA-256 of the final rendered text, the license of every
text it reuses (synthetic text: the project's own, with the generator provider's output terms recorded for
redistribution; any text from a public benchmark: that benchmark's DATA license, and only those with commercial use
allowed per the G3 research, output/neg_bench_research/), the readers' ids, and the overlap check's result. An item
missing any field does not freeze. Public items, if any, form a separate part of the set, never mixed into the
headline (review point 2, settled here).

## 7. Making it hard to break

- Answer balance: correct option positions uniform per kind; for kinds 1 and 2 the yes share is 50% plus or minus 5
  per kind and per level (checked by Python).
- Cue-only check (Opus blocking point 3): run on the full candidate pool (1.5 N, at least 150 per kind), not the
  pilot: a classifier answering from options and question stem without the case, trained and scored with held-out
  folds (5-fold), plus a no-case ablation of the bare model. The pre-registration states the cue accuracy each kind
  can detect with power 0.80 at its pool size (about chance + 12 points for yes/no at 150 items, alpha 0.05);
  each must not beat chance on the exact binomial test; a kind that fails goes back to the generator, and the
  whole kind is regenerated, never filtered item by item to pass.
- Surface cues checked by Python: the correct option is not the longest, nor the one with most word overlap with
  the case text, more often than chance; the correct option's numbers show no rounding pattern the wrong options
  lack.
- Paraphrase stability: 10% of items get a second wording; the gold must not change.

## 8. Order of work

1. This draft, then a separate design review (one Sonnet round done, then one Opus GO or NO-GO), changes applied.
2. Build tools/neg_bench_overlap.py, the training manifest, the power script and the item builder with fixtures;
   gate checks.
3. Pilot on pilot-only cards, at least 10 per kind and difficulty level (at least 120): difficulty, reader checks,
   power script on the pilot. Waits for the generator choice and, on the Claude API path, for Seckin's own approval
   line (D-1011).
4. Pre-registration committed (rules, scoring, power, cutoffs, scripts' hashes).
5. Generate the candidates (waits like step 3), overlap check, readers, the cue check on the full candidate pool,
   then the seeded draw of N per kind and level, then Seckin's 20% audit, freeze with SHA-256.
6. Run the three columns with their own shutdown. Only the questions and options leave the laptop; the gold, the
   declarations and the audit stay on it, and scoring is Python on the laptop. Whether test questions may go into a
   RunPod package at all (rp_model.py refuses items carrying held-out marks; WORKING-STORE-A) is an operator
   decision before step 6; until it is made, step 6 does not start.

## 9. Open points for Seckin (step 2 does not wait for them; steps 3 and 5 wait for the generator point; step 6 waits for all)

- Whether this set stays a validation benchmark (as written, allowed by NEG-SYNTH-A) or becomes a final test
  (needs his change to NEG-SYNTH-A).
- Step 6 transport of test questions to a rented machine (section 8), and column 2 sending them to a cloud API.
- The generator: Claude API (D-1013 path) or the open model; the readers must then be another family. With a
  Claude generator the D-1013 annotators (Opus, Haiku) are refused as readers, and column 2 (the cloud model) would
  share the generator's family; both are his to weigh.
- The generation budget: the 120 USD Claude API cap of D-1599 is for the public benchmarks; this set's own cap is
  his to set.
- Whether a +10 pass mark matches what Seckin wants the set to show, given the power figures in section 5.

## 10. Revision 4 (D-1618, the Opus review of revision 3)

Blocking points 1 to 3 are applied in place (sections 3, 8, 9). The rest, binding over earlier text:

- Section 5, from candidates to headline: N per kind and level are drawn by a seeded random draw from the items
  that passed every check; a shortfall is filled by generating more with the frozen settings, never by relaxing a
  check.
- Section 5, pilot: with at least 10 cards per kind and level, a cell where a pilot-based step still cannot be read
  (fewer than 10 kept cards) uses the fixed defaults: margin cuts at the declared generator bands, no level dropped,
  reader floor kappa 0.6, discordant share 0.30.
- Section 2, Holm: power is simulated with the true 3 vs 2 effect set to zero (the conservative choice, giving power
  at alpha 0.025). A 3 vs 2 rejection in the direction of column 3 supports "Shimmer adds to the trained model";
  in the other direction it is reported as such, and the set is not called passed.
- Section 4, audit fail: when a pool's audit upper bound reaches 15%, the pool is rebuilt from its kind's settings,
  and a new audit sample is drawn.
- Section 7, paraphrase stability: measured as the second reader giving the same answer on both wordings; a change
  removes the item and is counted.
- Section 7: the cue check runs once, on the full candidate pool, after overlap and reader checks and before the
  audit draw; a kind that fails is regenerated and checked again before any audit sample is drawn.
- The power table was confirmed by the reviewer (all eight values match the normal approximation).
