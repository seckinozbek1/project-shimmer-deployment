# Negotiation scale, floor, ceiling and bar, dated file (D-1101): rules frozen

Status: rules and thresholds frozen with this file, 29 November 2026, before any ceiling is computed. Written by a
helper from the sources listed below and revised after two blind Opus reviews; no model output, no label, no answer
key and no Shimmer, B1 or cloud figure on a validation or test set was read. The only system figures quoted are the
alpha figures already in the sources (D-928, D-931, D-932), labelled "origin unsettled" (section 7).

The freeze is completed by the lead: commit, SHA-256 recorded in DECISIONS.md under a decision id, before the first
ceiling is computed and therefore before the B1 and cloud development reading and the validation reading (D-1101
items 1 to 3; FOR_SECKIN 29 Nov 18:42 step 4 and 18:35 step 3). Every rule and threshold below is fixed now. The
computed values (floors, ceilings, intervals, shares, the bar) are not written into this file: they go into the
companion record docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md, written later, each value computed by the
rule written here, never chosen, with its source file and SHA-256. That record changes no rule in this file. A slot
below marked "companion record" names where its value will be written.

Sources: docs/loop/private/FOR_SECKIN.md (29 Nov 18:42 Bilgi; 18:35 SORU with the operator's yes, 19:20);
docs/loop/DECISIONS.md (D-709, D-712, D-842, D-871, D-872, D-919, D-995, D-1017, D-1019 to D-1021, D-1091, D-1101;
D-928, D-931, D-932 for the alpha figures); docs/loop/stages/NEG_BAR_AMENDMENT_20261126_retire.md;
docs/loop/stages/BETA_PREREG.md; docs/loop/stages/drafts/NEG_RULE_CEILING_REAL_CARDS_20261129.md (fixture and proxy
figures); tools/score_neg_advisor.py (`item_parts`, `agreement`, `open_point_part`, `macro_f1_two`, `red_line_part`,
`BAR_FIGURES`, `CLASS_FLOORS`, `BAR_MARGIN`, SEED); tools/score_negotiation.py (`bca`); config/neg_advisor_dev.json.

## Decisions frozen with this file (agent decision, two blind Opus reviewers, 29 Nov 2026)

1. Label ceiling health floor: the lower labeller's first round against the card answer must be at least 0.80; 0.70 counts as unhealthy.
2. Rule ceiling health floor: no absolute floor; ceiling minus floor at least 0.20 (reviewers said 0.15 and 0.20; the stricter is taken), plus the narrow-scale test.
3. Undecidable cap 0.25; clustered undecidable rows keep all rows as the full score with the decidable-rows figure beside it.
4. No partial regeneration of selected items (one reviewer allowed seeded partial regeneration; the safer option is taken); regeneration only above 0.25, as a fresh draw of the whole set (fallback step 6), recorded before any arm is read.
5. A claim needs both conditions: D-842 primary in raw 0 to 1 units (0.10), half the gap added in scaled 0 to 100 points.
6. B1 and the cloud run on development items only (cloud cap 2 USD, D-1101); the D-842 sides are read against their development figures, a stated limit; running them on validation is left open for the operator.
7. The alpha figures are "origin unsettled"; section 7 stays "not established" until check (d) is run; nothing in the bar depends on them.
8. The 18:42 figures 0.73 and 0.725 are corrected in section 2.3 (fixture figures).
9. Bar figures are `BAR_FIGURES` (M1, M1m, M10, M4, M7p, M7r, M8); M2, M5 and the red line are indicator only; status of each in section 5.
10. Rules frozen now, values in the companion record docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md.
11. `open_stance_m4` fixed at false, the value config/neg_advisor_dev.json holds now.
12. Intervals use the project's BCa paired cluster bootstrap, items as clusters, 2000 resamples, seed 20261113.

## 1. Measures in scope

All measures are computed per item by `tools/score_neg_advisor.py` `item_parts` and aggregated by its `FIGURES`
functions, unchanged.

Label-dependent (the labellers mark article, wording, stance and red line; these feed the key):

| measure | what it is | figure function |
|---|---|---|
| M1 | conflict per proposal, (key conflict, arm conflict) pairs | `macro_f1` over the key's classes |
| M5 | stance consistent with the key's conflict (no_conflict with accept; conflict with reject or counter) | `_rate` (hit share) |
| M2 | alignment per article and party (aligned, opposed, not_stated) | `macro_f1` |
| RL (red line) | on proposals resting on a declared red line with a held or not held outcome, the arm's holding stance agrees with held (`red_line_part`, `agree / on_declared`) | share |

Rule-scored (the key's fate is written by the card rule in Python; labeller agreement does not touch them):

| measure | what it is | figure function |
|---|---|---|
| M10 | open point: movable (open, changed) against settled (kept, removed), from the key's fate | `macro_f1_two` |
| M4 | stance matches fate: accept with kept, counter with changed, reject with removed, and open with open only when `open_stance_m4` is true | `_rate` |

M4 setting, fixed now: `open_stance_m4` is false. Checked in config/neg_advisor_dev.json line 13 (set false again on
21 Nov 2026 under D-919, round 4 not adopted; config/neg_synth_v2.json declares no such key). Floor, ceiling and every
arm are scored with false. A change to true needs a new dated decision before the reading it affects, and then every
figure in the companion record is recomputed with the new value.

Headline base: rows the labeller marks conditional are out of every headline figure and reported apart (D-1091).

## 2. Floor and ceiling per measure

Sets: v2pilot_1 (its 24 assembled positions: 1, 2, 3, 6, 12 to 19, 24 to 29, 37 to 41, 43), v2dev_1 (48 cards),
v2val_1 (not drawn on record; drawn before the validation reading). Floor and ceiling are computed per set, with no
model output, and a figure on a set is scaled with that set's own floor and ceiling.

### 2.1 Floor (all six measures)

The floor is the best constant answer: the single answer value, the same on every row, that gives the highest figure
on that set's rows, scored by the same figure function as the arms. For M1 and M2 the candidate constants are the
key's classes; for M5, M4 and RL the stance values accept, counter, reject (open is not a candidate for M4, since
`open_stance_m4` is false); for M10 movable and settled. Ties take the first in that listed order. A constant that
leaves a class with no F1 (`macro_f1_two` returns None) is not a candidate.

### 2.2 Label ceiling (M1, M5, M2, RL): one definition

Each labeller's first-round labels (before any settling between labellers) are taken as a reader's answers and
scored against the card answer (the card's declared key), through the same `item_parts` path and figure functions as
an arm. The label ceiling of a measure is the lower of the two labellers' figures; the mean of the two is written
beside it, for information. It is computed on the pilot's 24 items, the headline base of D-1091. Its 95 percent
interval is the bootstrap of section 4. The inter-labeller agreement is not part of this ceiling; per field it is
reported apart by `agreement` (kappa, raw agreement, single-class label, AM-1).

Why first round: in a settled item the labels must equal the card, so a settled-label ceiling is 1.0 by construction
(18:42, second point).

Values to be written in the companion record, per measure (M1, M5, M2, RL): label ceiling of the lower labeller with
its 95 percent interval, mean of the two, floor on the pilot 24, and the GEN_LABEL2 pilot first-round label file
(role S output, path and SHA-256).

Declared choice: the label ceiling exists only on the pilot (the only labelled first round). The same label ceiling
is carried to v2dev_1 and v2val_1; their floors are computed on their own keys.

### 2.3 Rule ceiling (M10, M4)

The rule ceiling is "following the card's rule", with no fitting: the map from `fate_rule.table` in
config/neg_synth_v2.json, as in NEG_RULE_CEILING_REAL_CARDS_20261129.md (declared-rule ceiling): M10 answers movable
when the row's declared open plus changed is at least 0.5 (a tie goes to movable); M4 answers the row's largest
declared fate over kept, changed and removed (open is not scored, `open_stance_m4` false). Scored with
`open_point_part`, `macro_f1_two` and the `item_parts` M4 hit rule. The fitted ceiling (in-sample, about 0.02 to 0.05
higher) is reported beside it, never used for the scale. Computed on all rows and on decidable rows (key_status not
`cannot_tell`).

Values to be written in the companion record, per set (v2pilot_1 24 positions; v2dev_1 48 cards; v2val_1 after its
draw): M10 and M4 rule ceiling and floor on all rows and on decidable rows, undecidable share, spread test p, and the
role S output file of rule_ceiling.py `--set <name>` (script SHA-256 9eaf5707..., output path and SHA-256).

Planning figures only (fixture and proxy cards, not real cards; NEG_RULE_CEILING_REAL_CARDS_20261129.md): declared
rule M10 0.690 against constant 0.352 on 48-card proxy sets; M4 open on 0.562 against 0.375; undecidable share 0.163;
half-width at 24 positions about 0.05 to 0.10. These never enter the scale.

Correction of the 18:42 wording ("tavanlar 0,73 ve 0,725" for decidable rows only), fixture figures only: 0.73 is M10
on decidable rows (fitted 0.733, declared rule 0.732). 0.725 is M4 with open stance off, fitted, on all rows, not on
decidable rows. M4 on decidable rows is 0.779 (open off) and 0.622 (open on). None of these enters the scale.

## 3. The 0 to 100 scale

For a measure m, an arm's raw figure x on set s:

    S = 100 x (x - floor[m, s]) / (ceiling[m, s] - floor[m, s])

floor is section 2.1; ceiling is the label ceiling (M1, M5, M2, RL) or the rule ceiling (M10, M4). 0 is the best
constant answer, 100 the ceiling. Scores are not capped at 100, and they are not floored at 0: a figure above the
ceiling scores above 100, a figure below the best constant scores below 0. Shimmer, B1 and the cloud are each shown
on this scale beside their raw figure. A scaled half-width is 100 x half-width / (ceiling - floor).

## 4. Uncertainty

- Interval: the project's 95 percent BCa paired cluster bootstrap (GATE-SCORE-A; BETA_PREREG.md "Interval"),
  computed with `tools/score_negotiation.py` `bca` as the scorer calls it: items are the clusters, resampled with
  replacement, all of an item's rows move together; 2000 resamples; seed 20261113 (the scorer's SEED). Where two arms
  are compared, the resample is paired by item. Half-width = (upper bound minus lower bound) / 2. A resample where the
  figure is undefined is left out and its share reported.
- Narrow-scale rule: if (ceiling - floor) < 2 x half-width on a set, the scale is narrow on that set; only the raw
  figure is shown, with no scaled score and no bar on that measure and set. The half-width in this test is the
  ceiling's own bootstrap half-width on that set, computed with no model output, so the test is decided before any
  arm is read. Example from the 18:42 plan: M4 range 0.21 against about plus or minus 0.09 at 24 items, which gives
  about plus or minus 43 scaled points; it is narrow only if 0.21 < 0.18, so the real figures decide.
- Beside every arm figure: the chance test of D-872 (tools/chance_test.py, at least 10,000 shuffles, seed 20261121)
  and the coverage check of D-871 (above 5 percent not answered: no score).

## 5. The bar rule

Inputs: B1 and the cloud on v2dev_1 only (never v2val_1; Shimmer's figure is not read at this step). The cloud arm is
approved for development items only, with a cap of 2.00 USD (D-1101 item 1).

1. Paired bootstrap on the gap G = cloud - B1, raw figure, per measure: section 4's BCa paired cluster bootstrap,
   items present in both arms, 2000 resamples, seed 20261113, 95 percent interval.
2. If the interval includes zero, or the point estimate of G is not above zero (the cloud is not above B1), there is
   no bar for that measure. It stays indicator only, and "inconclusive" is an allowed verdict, written as such.
3. Otherwise the half-gap bar on the scaled figure: bar_S = S(B1) + 0.5 x (S(cloud) - S(B1)), computed with
   v2dev_1's floor and ceiling. The bar is carried to validation in scaled points, and the validation figure is
   scaled with v2val_1's own floor and ceiling. Inside one set the half-gap is the same in raw and scaled units (the
   scale is linear); the scaled unit is used because the dev and validation floors and ceilings differ.
4. A claim needs both conditions. The D-842 form is primary, in raw 0 to 1 units of the figure (`BAR_MARGIN` 0.10 in
   tools/score_neg_advisor.py): Shimmer at least 0.10 above B1 and at most 0.10 below the cloud. The half-gap bar is
   an added condition, in scaled 0 to 100 points. When only one holds, the measure is reported as indicator only
   with both readings shown. Neither replaces the other, and neither is lowered.
5. Stated limit on where D-842 is read: D-842 reads both sides on the same validation items, but B1 and the cloud run
   on development items only (the cloud is approved for development items only, 2 USD cap, D-1101). So the "at most
   0.10 below the cloud" side is read against the cloud's development figure, and the "at least 0.10 above B1" side
   against B1's development figure, while Shimmer's figure is its validation figure. Raw figures from two sets with
   different floors and ceilings are not on the same items; every report says so beside the reading.
6. The factor 0.5 ("half") is fixed now. Disclosure: it was chosen with the alpha figures known (D-928, D-931, D-932,
   origin unsettled, section 7: Shimmer M10 0.393, M4 0.299 on 31 items; the cloud M10 0.381, M4 0.295 on its 20; M1
   0.955). The alpha B1 was refused by the oddity alarm, so no alpha B1-to-cloud gap was known. No v2 card figure of
   any arm was known. No rule in this section depends on the alpha figures.
7. Bar figures and their status. The scorer's bar figures are `BAR_FIGURES` in tools/score_neg_advisor.py: M1, M1m,
   M10, M4, M7p, M7r, M8 (NEG_BAR.md, D-709, D-711 item 3, D-712).
   - M1: line 1, 0.60, keeps its target (D-995); scaled and barred here.
   - M1m (M1 on the proposals whose conflict needs a stance's meaning): line 1 with M1, 0.60 and the conflict-class
     floor, keeps its target; not scaled by this file (no label ceiling is defined for it here), reported beside M1.
   - M10 and M4: lines 2 and 3, the 0.60 bar retired on 26 Nov (D-995, NEG_BAR_AMENDMENT_20261126_retire.md),
     recorded as "original bar D-709, not reached", not lowered; scaled and barred here by this file's rule only.
   - M7p and M7r (approach precision and recall against the key's approach targets): line 4, M7r 0.80 and M7p 0.70,
     unchanged; not scaled by this file.
   - M8 (share of pieces whose key-mode checks all hold): line 5, 1.0, unchanged; not scaled by this file.
   - M2, M5 and RL are not bar figures (`BAR_FIGURES`; scorer comment beside `CLASS_FLOORS`). For them the scale and
     the bar rule are computed and reported as indicator only, unless an operator decision adds them.
   - 0.60 still holds for labelling agreement (kappa, `KAPPA_FLOOR`) (FOR_SECKIN 18:35).
8. D-712 per-class 0.60 floors. DECISIONS.md D-712 (16 Nov) set them; `CLASS_FLOORS` places each on the line of its
   figure: M1 and M1m on the conflict class (line 1), M10 on the movable class (line 2), M4 on each fate kept,
   changed, removed (line 3). D-995 and the 26 Nov amendment retire lines 2 and 3 and name no class floor. Read here:
   the M10 and M4 class floors no longer gate, since their lines no longer gate; the line 1 conflict-class floors on
   M1 and M1m stay. Per-class rows of M10 and M4 are reported beside the figure. No 26 Nov text retires the class
   floors by name; that wording is the operator's to confirm (open point 2).

Values to be written in the companion record, per measure: B1 dev raw, cloud dev raw, G and its interval, bar_S, and
the B1 and cloud v2dev_1 score output file (path and SHA-256).

## 6. Health threshold and fallback order

A measure is healthy on a set when all of these hold (fixed now):

- H1a, label-dependent measures (M1, M5, M2, RL): the label ceiling (the lower labeller's first round against the
  card answer) is at least 0.80. A label ceiling of 0.70 counts as unhealthy.
- H1b, rule-scored measures (M10, M4): no absolute floor on the rule ceiling; ceiling minus floor is at least 0.20 on
  that set.
- H2: the scale is not narrow (section 4).
- H3, label-dependent measures only: on the fields that feed the measure, the first-round labeller-to-card agreement
  is at the bar by `agreement` and `at_bar` (kappa at least 0.60, or a single-class field at raw agreement 1.0).
- H4, M10 and M4 only: undecidable share at most 0.25 of rows.

An unhealthy measure gets no bar and no B1 and cloud check (18:42 step 4: the check runs only on healthy measures);
it is reported as indicator only.

Fallback order (18:42 step 3), applied in this order:

1. Diagnosis, free: per-field agreement and confusion table ("accept" against "support" is the known suspect), by
   structure and by round. Disagreement in a few items: an item problem. Spread over one field: a definition problem.
   A low rule ceiling: a card rule problem.
2. Indicator only (0 USD).
3. Decidable rows only (0 USD; section 8 decides whether it applies).
4. Partial credit, or scoring abstention (about 1 USD rented check).
5. Ask which of two wordings stayed (about 1.5 to 3.6 USD per arm).
6. Redefine the card rule or the field and regenerate: always a fresh draw of the whole set, never of selected items
   (24 items about 2 to 6 USD, one day).
7. A larger set, in 1.0.

A step above 0 USD goes through the normal spend rules; none is taken without its own record.

## 7. Why alpha M4 (Shimmer 0.299, cloud 0.295) sits below the constant answer (0.36)

Not established. The alpha figures are labelled "origin unsettled" wherever this file quotes them, and nothing in the
scale, the health rule or the bar depends on them. This section stays "not established" until check (d) below is run.

What the sources give:

- The 0.36 is not a constant on the alpha set. It is the v2 sampler's simulated constant on fixture cards (D-1019
  rerun: 0.363, open stance on), a different card generator and possibly a different M4 setting. The alpha M4 was
  scored with `open_stance_m4` false (config note: every earlier figure was scored with false). The two numbers are
  on different sets and are not directly comparable.
- Under the v1 sampler, stances and fates were drawn from separate draws against constant shares (D-1017). When the
  fate is independent of anything an arm can read, an arm's expected hit rate is the sum over fates of (share of its
  answers with the matching stance) x (share of that fate), which is at most the largest fate share, and is equal to
  it only for an arm that always gives the majority stance. So any arm that varies its stance scores at or below the
  constant, in expectation. This would fit both arms sitting together (chance p 0.938 for Shimmer, D-928) and the
  per-fate floors (kept 0.46, changed 0.00, removed 0.31), but only if the 31 items were sampler cards.
- The records go the other way: D-928, D-1017 and BETA_PREREG.md record the 31 untouched alpha items as real items,
  so their chance-level reading is "an observed result, not this construction". FOR_SECKIN 18:35 attributes the
  alpha reading to random fates on made-up items; that cause is not evidence for the 31 items, because the records
  call them real.

What would settle it (free, no model call): (a) the best constant M4 on the alpha's 31 untouched items and the cloud's
20, with `open_stance_m4` false; (b) the fate shares on those items; (c) each arm's stance shares on M4 rows and the
expected hit rate under independence from (b) and (c), against the observed 0.299 and 0.295; (d) the origin of the 31
items (sampler v1 cards or real records).

## 8. Decidable rows as the full score for M10 and M4

Decision rule, fixed now. On a set, the decidable-rows figure replaces the all-rows figure as the full score of M10
or M4 only when all of these hold; otherwise all rows stay the full score and the decidable-rows figure is shown
beside it:

- D1: the spread test (permutation null of the rule-ceiling draft, 2000 shuffles, seed 20261113) on that set's cards
  gives p above 0.05, so undecidable rows are spread, not clustered. When they are clustered (p at most 0.05), all
  rows stay the full score, with the decidable-rows figure shown beside it.
- D2: the undecidable share is at most 0.25 of rows (the cap).
- D3: the decidable rows keep at least 16 items with at least one decidable row of each class the figure needs.
- D4: the all-rows scale is narrow (section 4) or fails H1b, and the decidable-rows scale is neither.

Regeneration: no partial regeneration of selected items. Only when the undecidable share on a set is above 0.25 is
the set regenerated, and then as a fresh draw of the whole set (fallback step 6), recorded with its seed and reason
before any arm is read on that set.

The choice is made per set from card counts before any arm is read, and the same choice is used for B1, the cloud
and Shimmer. On the proxy sets 46 percent of 48-card sets showed clustering at p at most 0.05, so D1 may often hold
back this option; the real figure comes from role S.

The rule ceiling is reported as a health finding in every report: all rows and decidable rows, with the undecidable
share, the spread test p, and the card positions holding the most undecidable rows (counts and positions only).

## 9. Order of events

1. Freeze this file's rules (commit and SHA-256 under a decision id), before any ceiling is computed.
2. Role S: rule ceiling and floor on v2pilot_1 and v2dev_1 (free, no model output), written to the companion record.
3. Pilot labelling; then the label ceiling, the floors and the health reading, written to the companion record.
4. B1 and the cloud on v2dev_1 only; the cloud capped at 2.00 USD. Shimmer's figure is not read.
5. The bar computed by section 5, by rule, written into the companion record
   docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md (committed, SHA-256 recorded), with no change to this file's
   rules.
6. v2val_1 drawn; its floor and rule ceiling computed (no model output) and recorded in the companion record.
7. The validation reading, once.

No bar is ever lowered after a number is seen. A rule in this file changes only under a new dated decision written
before the reading it affects.

## 10. Open points for the operator (not decided here)

1. B1 and the cloud on validation items. D-842 reads both sides on the same validation items; under D-1101 B1 and the
   cloud run on development items only, so section 5 item 5 reads them against development figures. Running B1 and
   the cloud on v2val_1 would remove that limit; it needs the operator's own yes and new money above the 2 USD cloud
   cap. Not decided here.
2. D-712 class floors on M10 and M4: section 5 item 8 reads them as no longer gating with lines 2 and 3; no 26 Nov
   text says so by name.

## 11. Limits

- Made-up items: every set here is synthetic (sampler v2); never a final test, never called untouched or final.
- Same-family generator and labeller where that applies: the OLMo generator and labeller share a family (D-955); for
  cards from the Claude API generator, the annotators (Opus, Haiku, D-1013) and the cloud arm are Claude models too.
- n = 24 on the pilot: the label ceiling rests on 24 items, and the half-width there is about 0.05 to 0.10, so any
  "between B1 and the cloud" reading is coarse. v2dev_1 has 48 cards.
- The label ceiling is measured on the pilot only and carried to dev and validation (section 2.2).
- B1 and the cloud are read on development items only, against Shimmer's validation figure (section 5 item 5).
- Class F without "in round k" is a declared choice of the sampler (D-1020).
- The 0.80 label health floor, the 0.20 rule range, the 0.25 undecidable cap and the D-842-plus-half priority are set
  in this file and take effect at the freeze commit.
