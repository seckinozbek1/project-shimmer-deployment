# Negotiation scale and bar: filled values (companion record)

Rules: docs/loop/stages/NEG_SCALE_AND_BAR_DATED_20261129.md, frozen in c610096e (SHA-256 7687b2e8c73b34dd...) before any of the figures below was computed. This record only fills values; it changes no rule.

Status: partial. Rule ceilings and floors are filled. Label ceilings on the 24 pilot items are filled. The development bar is filled (section "Development bar", 2 Dec 2026, D-1155) from the only development reading that has B1 and cloud figures, with its gate line beside it. Still TO BE FILLED: the scaled B1 and cloud values and the floor and ceiling the bar was scaled with (role S SCORE.json, drafted request REQUEST_ROLE_S_DEVBAR_VALUES), and the v2val_1 floor and rule ceiling (section 9 step 6, after this commit). Update 2 Dec 2026: the v2val_1 M10 and M4 rule ceilings and floors on the 40 kept positions are filled (section "Validation set v2val_1"); the v2val_1 floors of M1, M5, M2 and RL are still to be filled.

## Rule ceilings and constant floors on the real cards (no model output)

Source: role S hand-back S_NEG_RULE_CEILING.json, 29 Nov 2026 20:11. The source is the lead's read-only script rule_ceiling.py (role S copy SHA-256 203f983f...), with fate_sim.py (5e3e62a2...), tools/neg_synth.py aa249548..., tools/score_neg_advisor.py b55e2cc7... and config/neg_synth_v2.json 206c9748.... Figures are the declared rule ("rule") and the best constant answer ("const"), each with the 95 percent item-resampled half-width the script prints. M4 is read with open stance off, as frozen (open_stance_m4 false, D-919).

| Set | Cards, rows | Undecidable share | M10 rule | M10 const | M10 spread | M4 rule | M4 const | M4 spread |
|---|---|---|---|---|---|---|---|---|
| v2pilot_1, 24 assembled positions | 24, 151 | 0.106 | 0.640 ±0.066 | 0.381 ±0.022 | 0.259 | 0.671 ±0.088 | 0.388 ±0.065 | 0.283 |
| v2pilot_1, all 48 | 48, 312 | 0.115 | 0.687 ±0.045 | 0.367 ±0.021 | 0.320 | 0.713 ±0.061 | 0.420 ±0.061 | 0.293 |
| v2dev_1, all 48 | 48, 327 | 0.162 | 0.699 ±0.048 | 0.350 ±0.018 | 0.349 | 0.679 ±0.061 | 0.431 ±0.049 | 0.248 |
| v2val_1 | card folder absent on role S side (not drawn yet) | no figure | | | | | | |

Decidable rows only (shown beside, per the frozen rule):

| Set | M10 rule | M10 const | M4 rule | M4 const |
|---|---|---|---|---|
| v2pilot_1, 24 positions | 0.685 | 0.395 | 0.750 | 0.347 |
| v2pilot_1, all 48 | 0.726 | 0.376 | 0.773 | 0.383 |
| v2dev_1, all 48 | 0.730 | 0.349 | 0.737 | 0.429 |

## Health readings under the frozen rules

- Rule-ceiling spread at least 0.20: holds on every set read (lowest 0.248, M4 on v2dev_1).
- Undecidable share at most 0.25: holds on every set read (0.106 to 0.162).
- Spread of the undecidable rows: v2pilot_1 24 positions not clustered (dispersion 28.8 on 23 df, permutation p 0.171). v2pilot_1 all 48 clustered (p 0.030). v2dev_1 clustered (p 0.010; most: positions 3, 19 and 43 with 4 each). Where clustered, all rows stay the full score, the decidable-rows figure is shown beside it, and nothing is regenerated (share under 0.25).
- Narrow-scale test (range under 2 x half-width): not narrow on any set read; the smallest is M4 on the 24 positions, a 0.283 range against a 2 x 0.088 = 0.176 bound.
- These are rule-ceiling health findings only. The measure's health also needs the label ceiling (TO BE FILLED).

## Development reading set: the 22 assembled v2dev_1 positions (D-1103)

Source: role S hand-back S_NEG_RULE_CEILING_DEV22.json, 29 Nov 2026 21:55. The script is rule_ceiling.py ac98178e. Positions are 8, 9, 11, 12, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33 and 34 (GEN_API7_PILOT 2, GEN_API8_MAIN 5, GEN_API9_MAIN 15). The sorted item id list SHA-256 is 0c59c1f2.... Figures use the BCa interval, items as clusters.

| Measure | Rule ceiling [95% BCa] | Constant floor [95% BCa] | Range | Narrow test | H1b (range at least 0.20) |
|---|---|---|---|---|---|
| M10, all rows | 0.713 [0.640, 0.787] | 0.368 [0.341, 0.394] | 0.345 | not narrow (bound 0.147) | holds |
| M10, decidable rows | 0.728 [0.641, 0.818] | 0.360 [0.335, 0.385] | 0.368 | not narrow | holds |
| M4 (open stance off), all rows | 0.679 [0.568, 0.778] | 0.417 [0.351, 0.494] | 0.262 | not narrow (bound 0.210) | holds |
| M4, decidable rows | 0.708 [0.579, 0.806] | 0.417 [0.352, 0.520] | 0.292 | not narrow | holds |

Section 8 on the 22 positions:
- 139 rows, undecidable share 0.180, under the 0.25 cap.
- D1 spread test p 0.196: not clustered.
- D3 keeps 22 items, at least 16.
- D4 does not apply.
The full score is all rows, with the decidable-rows figure beside it. The 48-card values stay in the tables above.

## Label ceilings and labeller agreement on the 24 pilot items

Source: role S hand-back S_GENLABEL2_PILOT24_COMBINE.json, 29 Nov 2026 21:17. This is the pooled reading the FINAL labelling pre-registration names (752ae4d7, SHA-256 1d819599). It covers 24 items, 414 rows and 377 headline-base rows (37 conditional rows are reported apart). It uses a BCa cluster bootstrap with items as clusters in sorted id order, 2000 resamples and seed 20261113. Each batch's recomputed figures equal its own measure file. The pooled round-1 label files are opus 6d25c4ef... and haiku dc8341ff..., 414 rows each.

| Field | (i) Opus vs Haiku kappa, round 1 [95% BCa] | (ii) Opus vs card | (ii) Haiku vs card | Label ceiling (lower) | Assessable under the frozen rules (kappa at least 0.60 and ceiling at least 0.80) |
|---|---|---|---|---|---|
| article | 0.983 [0.958, 0.995] | 0.995 | 0.984 | 0.984 | yes |
| proposal | 0.781 [0.690, 0.843] | 0.955 | 0.875 | 0.875 | yes |
| stance | 0.857 [0.796, 0.907] | 0.992 | 0.926 | 0.926 | yes |
| red_line (137 rows with a red line) | 0.874 [0.784, 0.934] | 0.745 | 0.759 | 0.745 | no: ceiling under 0.80 |

Health finding: on red_line the two labellers agree with each other (kappa 0.874) but not with the card (kappa against the card 0.22 for Opus and 0.26 for Haiku). Under the 18:42 diagnosis rule this points at the card's red-line answer or its definition, not at the labellers. The red-line measure is "not assessable on its key" for this pilot. It is indicator only and not a bar figure. The fallback order in the frozen file applies to it.

## Development bar (dated file section 5 and section 9 step 5; written 2 Dec 2026 under D-1155, before any arm runs on a v2val_1 item)

Source: role S hand-back S_NEGATT3_SCORE.json (2 Dec 2026, step NEGATT3_SCORE), scorer nat3_score_r20.py f9bb4262, which imports nat2_score.py unchanged; its G and bar code is nat2_score.py lines 381 to 417, the dated file's section 5 rule as written. The scorer output is SCORE.json SHA-256 7b543a8777f8def3c08c903bafc68bd7bdd050d77187198f331fd79f320dbc61 (role S side; rows file 6011f672...). The set is the 36 assembled v2dev_1 development items of attempts 2 and 3 (22 positions of D-1103 plus positions 35 to 48 of GEN_API12, D-1121). B1 and the cloud only enter G and the bar; Shimmer never does. Interval: BCa paired cluster bootstrap, items as clusters, 2000 resamples, seed 20261113. M4 with open stance off.

Why this reading: it is the only development reading that has a figure for both B1 and the cloud. Attempt 1 (NEG_DEV22, 22 items) wrote "no score" for both arms under D-871, and attempt 2 ended at the smoke no-go. Rule 20 of 1 Dec 2026 (Seckin, 2 Dec 11:30, D-1143) outranks the dated file's "no score" line: every arm gets a number, unanswered items count wrong, and the gate result is stated beside the figure. So the bar below is the section 5 rule applied to those full-coverage figures. No figure here was chosen; each is the scorer's own output.

Gate line, beside every value below (rule 20): coverage over the 5 percent line in every arm (not answered: B1 50.2 percent, cloud 13.0 percent, Shimmer 38.5 percent), smoke B1 no-go, read time 00:50 missed; the B1 arm also carries the NEG-READING-A oddity alarm ("okuma hatasi olabilir"). Ten items of chunks c1 and c2 never ran in the local arms and count wrong.

| Measure | B1 dev raw [95% BCa] | Cloud dev raw [95% BCa] | G = cloud minus B1 [95% paired BCa] | Section 5 step 2 | bar_S (scaled 0 to 100 points) |
|---|---|---|---|---|---|
| M1 | 0.261 [0.194, 0.349] | 0.886 [0.772, 0.944] | 0.626 [0.506, 0.717] | interval above zero: bar | 52.07 |
| M10 | 0.213 [0.162, 0.263] | 0.369 [0.302, 0.431] | 0.156 [0.082, 0.248] | interval above zero: bar | -19.53 |
| M4 (open stance off) | 0.222 [0.135, 0.341] | 0.410 [0.303, 0.503] | 0.188 [0.053, 0.320] | interval above zero: bar | -32.31 |
| RL | 1.000 [1.000, 1.000] | 0.964 [0.833, 1.000] | not computed | not assessable on its key (declared before any arm) | none, raw only |

M1m, M7p, M7r and M8 keep their own fixed lines (section 5 item 7) and are not barred here. M2 and M5 are indicator only.

How a validation figure is read against this bar (section 5 items 3 to 5, D-1105):
1. Half-gap condition: Shimmer's validation figure, scaled with v2val_1's own floor and ceiling (section 9 step 6, not yet computed), at or above bar_S.
2. D-842 condition, primary, raw 0 to 1 units, BAR_MARGIN 0.10: Shimmer at least 0.10 above B1's development figure in the table above, and at most 0.10 below the cloud's validation figure (D-1105: the cloud also runs on v2val_1, so the "below cloud" side is read against it). Raw figures from two sets with different floors and ceilings are not on the same items; every report says so.
3. Both conditions are needed for a claim. When only one holds, the measure is indicator only, with both readings shown. Neither is lowered.

Reading notes, written before any validation figure exists:
- The M10 and M4 bars are below 0, that is, under the best constant answer on the development set. This is because unanswered items count wrong and both B1 and the cloud sit under the constant floor on those measures. The rule keeps them as they are. On M10 and M4 the D-842 condition (at least 0.10 above B1's 0.213 and 0.222) is therefore the binding one.
- The bar rests on development figures whose gate failed in every arm. That is stated beside every reading against it, and it is not a reason to drop or change the bar.

The Shimmer arm in validation (D-1150, D-1152): from 2 Dec 2026 Shimmer's default configuration is the quote-checked system (Seckin 11:56, G-20261202-1157), so the Shimmer arm read against this bar in attempt 4 is quote-checked Shimmer (QS in NEG_DEV_ATTEMPT4_PREREG.md, 4ec9a375). The bar itself does not change: it is built from B1 and the cloud only. The same section 5 rule applies to QS. The selection of QS was made after seeing test results, so its validation reading is marked "selected on these test sets". Whether naming QS as the arm counts as a rule change is an open point below.

Not yet filled (drafted request docs/loop/stages/drafts/REQUEST_ROLE_S_DEVBAR_VALUES.md):
- the scaled values S(B1) and S(cloud) per bar measure, and the development floor and ceiling the scorer used. These come from its health file of ndev22_health.py on the 36 items: SCORE.json `verdicts.<M>.S_B1`, `S_cloud`, and the health file's `floor_dev22`, `ceiling`, `healthy` per measure, with the health file's SHA-256 (it equals SCORE.json `health_sha256`). They are not in the lead-side hand-back. bar_S is the scaled midpoint of the two raw figures, so these values fix nothing new; they only document the scale.
- v2val_1's floor and rule ceiling, section 9 step 6, computed with no model output once this record is committed. (Filled 2 Dec 2026 for M10 and M4 in the section "Validation set v2val_1" below; the M1, M5, M2 and RL floors on v2val_1 remain.)

Open points for the operator (not decided here):
1. Whether "the Shimmer arm is quote-checked Shimmer" needs its own dated decision under the dated file's last line ("A rule in this file changes only under a new dated decision written before the reading it affects"). The dated file names the arm "Shimmer" and defines no configuration, so no written rule changes. But QS's labels are partly B1's labels by its composition rule, which bears on the D-842 "above B1" side. A draft line follows; it is not recorded: "D-xxxx (date, lead): for attempt 4 and later validation readings, the Shimmer arm read against the development bar of NEG_SCALE_AND_BAR_VALUES_20261129.md is quote-checked Shimmer (D-1150), composed with B1 by quote_read.build_quote_arm; the bar, the D-842 margin, the factor 0.5 and every other rule are unchanged; every QS figure is marked 'selected on these test sets', and the share of QS labels taken from B1 is reported beside each figure."
2. Attempt 4 adds a "not sure" option and rule 21 scoring. The development figures above have no "not sure" option (A = 0 in every arm). The bar figures stay the rule's own figures (BAR_FIGURES through the scorer), with rule 21's budgeted figures beside them, never in their place.

## Validation set v2val_1: rule ceiling and floor on the 40 kept positions (dated file section 2.3 and section 9 step 6; written 2 Dec 2026 after the development bar, D-1157)

Source: role S hand-back of step V2VAL1_RULE_CEILING_KEPT40_R2 (2 Dec 2026), the sealed output RULE_CEILING_KEPT40_R2.json, SHA-256 784f5237645ed28394433aa4c878e7ba0dc5570295681ab291cb8ecc0c8cdd8e (sealed copy and hand-back copy equal), exit 0, no model output. The script is the lead's read-only rule_ceiling.py 3fd82bac36c350a740973f9652034a1cf723e3f05fdf2fc4ece582f432de70ca: ac98178e (the DEV22 script) plus a kept-ids reader only, proved to print the same lines as ac98178e on the DEV22 fixture (external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40). fate_sim.py 5e3e62a2. Role S ran it with the code of its clone at f16924b83744d853473b22c225593ab704f3d585 (the commit that generated v2val_1), clean before and after: tools/neg_synth.py aa249548..., tools/score_neg_advisor.py b55e2cc7..., config/neg_synth_v2.json e5ca683a.... Card folder: 80 cards, folder digest ff6aa91a....

Kept set: the 40 positions of the pre-registered set rule (per structure the first 10 assembled in seed order): 1 to 9, 11, 12, 13, 16 to 19, 23 to 26, 28, 29, 30, 32 to 37, 40, 42, 45, 46, 50, 54, 55, 61, 63, 70, 71. The tool derived them from role S's six KEPT_IDS files and checked them against this list; the counts are A1 16, B1 15, A2 3, B2 2, A3 2, B3 2. The files were confirmed byte for byte by the closing check V2VAL1_KEPT_IDS_CHECK (keptcheck.py 274dee84, all_equal true, hand-back S_V2VAL1_KEPT_IDS_CHECK.json SHA-256 2fc95a53a8e32d498e097e9fd64128e8828fdf1c2321ca43ae7800dbed89e4ef): each file digest equals the recorded one (A1 raw, the five kept_ids.py files after CRLF to LF, the form kept_ids.py recorded), each id-list digest equals the recorded one, and the 40 ids joined in step order give da40d1cf..., the labelling count's digest. The sorted id-list SHA-256 the tool prints is 7a78c82d... (another ordering of the same 40).

Figures use the frozen BCa interval of section 4 (items as clusters, 2000 resamples, seed 20261113); the script's percentile half-width is shown after the plus-minus sign for comparison with the tables above. M4 with open stance off. Floor = best constant answer (section 2.1). The fitted ceiling is shown beside, never used for the scale.

| Measure | Rule ceiling [95% BCa] | Constant floor [95% BCa] | Range | Narrow test (range under 2 x the ceiling's BCa half-width) | H1b (range at least 0.20) | Fitted ceiling (beside) |
|---|---|---|---|---|---|---|
| M10, all rows | 0.663 [0.611, 0.722] (±0.055) | 0.352 [0.335, 0.371] | 0.311 | not narrow (bound 0.112) | holds | 0.666 |
| M10, decidable rows | 0.714 [0.667, 0.766] (±0.049) | 0.357 [0.336, 0.379] | 0.356 | not narrow (bound 0.098) | holds | 0.714 |
| M4 (open stance off), all rows | 0.667 [0.603, 0.731] (±0.064) | 0.417 [0.367, 0.479] | 0.250 | not narrow (bound 0.128) | holds | 0.737 |
| M4, decidable rows | 0.778 [0.715, 0.840] (±0.062) | 0.376 [0.333, 0.405] | 0.402 | not narrow (bound 0.125) | holds | 0.803 |

Section 8 on the 40 kept positions:
- 40 cards, 254 rows; undecidable (cannot_tell) 58 rows, share 0.228, under the 0.25 cap (D2 holds).
- D1 spread test: Pearson dispersion 53.1 on 39 df, permutation p 0.056, not clustered (holds). The margin is small: p is just above 0.05. 14 cards have no undecidable row; the top 10 percent of cards hold 0.310 of them; most: positions 5 (6 of 13), 1 (4 of 6), 11 (4 of 7), 37 (4 of 8), 29 (3 of 6).
- D3 holds: M10 decidable rows keep 40 items (movable 109, settled 87); M4 decidable rows keep 39 items (kept 43, changed 30, removed 44).
- D4 does not hold for M10 or M4 (all rows are neither narrow nor failing H1b), so the full score is all rows, with the decidable-rows figure beside it.

Scale values carried into the attempt 4 reading (section 3, v2val_1's own floor and ceiling, full score all rows): M10 floor 0.352, ceiling 0.663; M4 (open stance off) floor 0.417, ceiling 0.667. Neither scale is narrow.

All 80 drawn cards, beside (not the kept set): 514 rows, undecidable share 0.232; D1 permutation p 0.011, clustered; M10 rule 0.678 [0.635, 0.718], floor 0.352; M4 rule 0.669 [0.618, 0.715], floor 0.434. The kept set's values above are the ones that count.

Still not filled for v2val_1: the floors of M1, M5, M2 and RL on v2val_1's own keys (section 2.2: "their floors are computed on their own keys"; the label ceiling is carried from the pilot). rule_ceiling.py computes M10 and M4 only, so M1 (a bar figure) cannot yet be scaled on v2val_1; this needs a separate role S count with no model output before the attempt 4 reading.

## Limits

Made-up items. (Written before the draw: "v2val_1 is not drawn yet, so the validation floor and ceiling wait for its draw." Since 2 Dec 2026 its M10 and M4 values are filled above; the M1, M5, M2 and RL floors still wait.) The half-widths are the script's percentile figures for this health reading; the bar itself uses the frozen BCa paired cluster bootstrap.
