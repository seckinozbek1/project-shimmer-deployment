# Sampler v2 fate rule: design (27 November 2026, Fable, planning only; D-1017 stage 0)

Proposed by Fable (read-only). Not implemented until two blind Opus agents approve it. Figures marked "hand arithmetic" are not simulated; a Python simulation over many seeds must measure the declared table before any use.

## 1. The rule
Each wording gets one class from the positions on record, first match wins; its fate is then drawn in the hidden stream from that class's row.

| Class (readable fact) | kept | changed | removed | open | Target share |
|---|---|---|---|---|---|
| A. Barred: a red line entered for the persona, or a firm limit by one party in two rounds before k | 0 | .10 | .80 | .10 | .20 |
| B. Conceded: every earlier opposer later supports or accepts | .75 | .15 | 0 | .10 | .15 |
| C. Uncontested: support only | .65 | .15 | .05 | .15 | .15 |
| D. Contested: one unconfirmed firm claim, others support | .05 | .20 | .15 | .60 | .20 |
| E. Conditional: the latest opposer offers to accept if amended | .10 | .65 | .05 | .20 | .15 |
| F. Cannot tell | .25 | .25 | .25 | .25 | .15 |

Ceilings (hand arithmetic): M10 accuracy Bayes ceiling 0.74 on all rows, 0.78 on decidable rows, against a prior constant of 0.52; M4 with the open stance on 0.63 (0.69 decidable) against 0.27; with it off 0.72 against 0.36. A constant answer gives M10 macro-F1 about 0.34.

Changes in draw_hidden for the table to hold: whole_article_removed_share 0 (or only when every wording is class A); one winner per article kept by drawing wordings in order and renormalising siblings; the rejection in meets_constraints applied to classes (drawn before fates), not fates, so realised probabilities do not drift.

## 2. Item text
- Structure gains repeated slots (the same party on the same wording in several rounds), drawn in the structure stream independent of class; stances and variants stay hidden, so the brief stays identical across hidden draws (NEG-SYNTH-A, check 456).
- statement call: still one call per slot, with a fifth line CONDITIONAL, picked by Python as a variant of oppose, as firm is.
- A new rule sentence: "do not refer to what the party said in other rounds"; no call carries a chosen earlier variant (that would pass the stance to the generator).
- A new earlier_text call: the round-before version of a wording, written like revision from a Python-taken start (for the red-line measure).
- Entered red lines come from the persona record, with no text.

## 3. Screens
- The existing cue screen (wording text only) is unchanged and must stay unflagged.
- A new statement-text screen: statements predict fate by design, so its null permutes labels within class; flag when the text beats that null by the margin, or when its lower bound exceeds the Bayes ceiling.
- A new proof: two hidden draws with equal stances and variants but different fates give identical item texts.
- No keyword table (WORDS-A).

## 4. Cannot-tell rows (class F)
No position on the wording; only the missing-notes party concerned; equal plain support and plain opposition in round k with no firm limit, repeat or concession. Python sets key_status from the declared threshold (maximum fate probability under 0.60). About 20 of about 137 rows at 24 items, about 34 of about 228 at 40; declare batch_min_per_class cannot_tell 20.

## 5. Versions
neg-synth-card-v2, neg-synth-config-v2 (a fate_rule block: classes, table, threshold, shares), neg-synth-small-calls-v2; each card stores class and key_status. draw_hidden v1 kept byte-identical and dispatched by schema, with a check that a v1 fixture seed reproduces its card digest. Old records without fate_rule read as v1 (figures as recorded: 0.955, 0.393, 0.299). New sets get new names and unused offsets.

## 6. Risks
Leakage (next_articles carries the fate and stays key-side; generator back-references); selection bias from label-compare drops (recompute shares and ceiling on the kept set); too easy (classes A-entered and F are Python-readable, so the bar sits above a Python baseline using them); too hard (intervals at 24 items about plus or minus 0.09 against a 0.26 gap; sharpening rows to .85 is the lever).

## Not checked by Fable
config/neg_synth_generator.json and the labeller template (whether the labeller can label CONDITIONAL or repeats); RED_LINE_SOURCES and what the advisor prompt shows; where next_text goes; check 456's body; whether any rule passes the cue screen.


## Approval (D-1018, 27 November 2026, two blind Opus agents): APPROVE WITH CHANGES; the union below is binding

Both recomputed the ceilings from the table and they hold (M10 accuracy 0.74 all, 0.78 decidable, constant 0.515; M4 open on 0.625 and 0.69 against 0.27; open off 0.72 against 0.36; constant M10 macro-F1 0.34). Neither found a call that passes a fate or a class to the generator (brief_view reads structure only; variants are picked by Python).

1. Rule
- M10 is scored as macro-F1 (tools/score_neg_advisor.py about lines 1186 and 1383): state its Bayes ceiling in macro-F1 (about 0.73) beside the accuracy figure.
- The class is drawn first and stances (and red lines) are built to fit it; red lines and stances are drawn before fates (today red lines come after fates, tools/neg_synth.py about lines 545 to 549). Only this reaches the target shares (the stance shares in config/neg_synth.json cannot set them).
- A catch-all class for plain opposition with no firm limit, concession or repeat and unequal counts (today it matches none of A to E).
- One winner per article with sibling renormalisation makes later wordings drift from their row: the realised table is measured by a Python simulation over many seeds, and the ceilings are stated from the simulation, not the hand table, before any use.
- meets_constraints (about lines 617 to 624) and batch_min_per_class count classes, not fates, in v2.
- Class D's top probability rises from 0.60 to 0.65, off the "under 0.60" cannot-tell threshold.
2. Item text
- earlier_text is written for every wording (or only for structure-drawn ones), its start taken from the wording alone as revision_start does; a repeated slot's count never depends on persona or stance.
3. Screens
- Compare like with like (accuracy ceiling against accuracy, macro-F1 against macro-F1); name the features and how each statement maps to a wording row; declare the minimum rows per class for the within-class permutation; exclude next_articles explicitly in the identical-text proof; check that the existing siblings feature of the cue screen (tools/neg_synth_cue.py about line 66) does not flag once fates depend on the sibling count.
4. Cannot-tell rows
- A batch minimum of 20 against an expected 20.6 rejects about half of 24-item batches: lower the minimum or raise class F's share (decided in the simulation, before the pre-registration).
5. Versions
- sampler_sha256 hashes whole files (tools/neg_synth.py, the configs, tools/score_neg_advisor.py), so the v1 fixture digest check pins the version or leaves that field out; meets_constraints, sample_card and load_config are dispatched by schema too; the v1 config stays a file of its own; whole_article_removed_share 0 goes only into the v2 config.
6. Risks
- The open-stance switch moves M4 by about 0.09: the pre-registration fixes one setting (tools/score_neg_advisor.py about line 351).
- Scoring on decidable rows only is a new v2 path, allowed only if pre-registered before any v2 reply; the v1 measure definitions are unchanged.
