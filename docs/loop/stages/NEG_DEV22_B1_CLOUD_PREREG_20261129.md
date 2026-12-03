# B1 and cloud development reading on the 22 assembled v2dev_1 items: pre-registration FINAL

Status: FINAL, 30 November 2026, committed before any B1 or cloud reply exists. Drafted 29 November 2026 and revised
30 November 2026 after two blind reviews (both NOT-OK) by a lead helper; every value formerly left open is filled
from its named source (section 10, item 21), and no target, measure, threshold, rule, set or scorer text was changed
in the filling. This file is docs/loop/stages/NEG_DEV22_B1_CLOUD_PREREG_20261129.md; its SHA-256 is recorded in
DECISIONS.md under a decision id before the B1 request and before the cloud intent is opened. No model output, label,
answer key, Shimmer figure or validation or test figure was read for this file.

Rules: docs/loop/stages/NEG_SCALE_AND_BAR_DATED_20261129.md (frozen in c610096e, SHA-256
7687b2e8c73b34ddce29677f2fb5e6da910de280a936cb23937dc90b648b631c), called "the frozen file" below. Values:
docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md ("the companion record"). Decisions: D-1103 (29 Nov 2026 21:27,
this reading), D-1105 (29 Nov 23:45: B1 and the cloud also run on v2val_1, the cloud there capped at 4.00 USD; the
D-842 "below cloud" side is read against the validation cloud figure), D-1106 (23:52: the 22 items are not labelled),
D-1108 (30 Nov 00:27: v2val_1 is drawn and generated before the development bar is written, a reorder of frozen
section 9; until the development bar is in the companion record no system runs on a v2val_1 item and the lead reads
no v2val_1 key, label or figure), D-1112 and D-1113 (money, section 7). Approval: FOR_SECKIN 29 Nov 18:35 with the
operator's yes (cloud, development items only, 2.00 USD). Nothing in this file changes a rule of the frozen file,
except as D-1105 and D-1108 decide (the operator's decisions).

What this reading sets: G (cloud minus B1) and bar_S per healthy bar measure, written into the companion record. It
reads no D-842 side and no Shimmer figure; those are read at the validation reading (section 6).

## 1. Items

- Set v2dev_1, the 22 assembled positions only: GEN_API7 pilot 2, GEN_API8 main 5, GEN_API9 main 15 (D-1103), fixed
  by generation status before any reply. Not a random draw: the items that survived assembly (section 9).
- Positions (role S, S_NEG_RULE_CEILING_DEV22.json, 29 Nov 21:55): 8, 9, 11, 12, 14, 15, 16, 17, 18, 21, 22, 23, 24,
  25, 26, 27, 28, 30, 31, 32, 33, 34 (GEN_API7_PILOT 2, GEN_API8_MAIN 5, GEN_API9_MAIN 15).
- Item-id digest: SHA-256 of the 22 item ids sorted, one per line, each ended by LF, UTF-8 (the GEN_LABEL2 item_list_sha
  form): 0c59c1f21368f8e289af3f4f69ee999aa9ca94b4199e2f07105540932d00e965. The prompts builder (ndev22_build.py), the
  health script and the scorer refuse a different digest, and NEG_DEV22_B1 launch.py ITEMS_SHA256 holds the same value.
- Hand-back digests of the three generation sources (as rule_ceiling.py printed them, S_NEG_RULE_CEILING_DEV22.json):
  GEN_API7_PILOT 75eaa217b8ee95037e915f71c995bf72cb3df3383254c55d0b7ecc01996303be, GEN_API8_MAIN
  a4c67f362310b21ad2307589e12d6a0a787f139be7a0081b1e93024c5fc3753f, GEN_API9_MAIN
  5c1b29bee0ae28e21842019fe8bb573744b1bfe77eb7bddf2c6673fc58ca1d8f.
- S_NEG_RULE_CEILING_DEV22.json SHA-256: 296f938d095a3e27c74bf1550bf031a34f13c16b73eba0c348431b4f5ed07d2d (hashed by
  its exact name in S_to_lead; equal to the rule_values_source value recorded in HEALTH_DEV22.json).
- Inconclusive is final for this reading: no item is added afterwards and no rule is lowered (D-1103). The other 26
  dev cards are not generated now.

## 2. Free counts before any arm (D-1103; frozen sections 2, 4, 6 and 8)

Every value in this section is computed with no model output and written here before the B1 request; the narrow test
and the health of every measure are decided here, before any arm is read (frozen section 4).

### 2.1 Rule-scored measures M10 and M4 (frozen 2.3, 8)

Role S recomputed on the 22 positions the constant floor, the declared-rule ceiling (M10, M4 with open stance off),
the undecidable share, the spread test (permutation p), the narrow-scale test and the section 8 tests D1 to D4 with
H1b (D3 needs at least 16 items). Script rule_ceiling.py (SHA-256
ac98178e20fbab8369cca771de7cf75fa192d269b66106c003341fe68ab8fdc4), code tree 2a23674d. The narrow-scale and D4
half-width is the frozen section 4 interval (BCa cluster bootstrap, items as clusters, 2000 resamples, seed 20261113)
of the rule ceiling; the percentile half-widths are printed beside. The 48-card values stay beside.

Script version (finding F). The frozen file names rule_ceiling.py 9eaf5707...; the dev 22 counts used ac98178e. Both
files were found in the lead helper's scratch folder (9eaf5707f27fcb0ef061638639d2bab2c55e2246d0c0e68ff26e10e512bcd824,
324 lines; ac98178e..., 574 lines; the role S copy of the 48-card run, 203f983f1e7fa81d00239d66aa5ddc7b279f062b4c62bf04dd91468e0277896a,
345 lines, sits between them). Diff of 9eaf5707 to ac98178e: the floor, rule-ceiling and spread code (declared maps,
the M10 and M4 item rows, the constant floor, the block's percentile half-widths, the clustering and permutation
test) is unchanged line for line. The changes are additions only: fate_sim.py read from beside the script, card
positions printed by set position, an absent or empty card folder printed with no figure, and the positions option
(the --source, --expect-counts and --positions arguments, the item-id digest, and a `section8` function that adds the
BCa interval of the rule ceiling and of the best-constant floor, re-chosen per resample, and the D1 to D4, H1b and
narrow tests). So the dev 22 floors and ceilings are computed by the frozen file's rule_ceiling.py code; the BCa
intervals and section 8 tests are the added function, written to the frozen sections 4 and 8.

| Measure | Rows | Floor [BCa] | Rule ceiling [BCa] | Range | Narrow | H1b | H4 | Full score by section 8 |
|---|---|---|---|---|---|---|---|---|
| M10 | all | 0.368 [0.341, 0.394] | 0.713 [0.640, 0.787] | 0.345 | not narrow (bound 0.147) | holds | holds | all rows |
| M10 | decidable | 0.360 [0.335, 0.385] | 0.728 [0.641, 0.818] | 0.368 | not narrow | holds | | shown beside |
| M4 (open off) | all | 0.417 [0.351, 0.494] | 0.679 [0.568, 0.778] | 0.262 | not narrow (bound 0.210) | holds | holds | all rows |
| M4 (open off) | decidable | 0.417 [0.352, 0.520] | 0.708 [0.579, 0.806] | 0.292 | not narrow | holds | | shown beside |

Source: companion record section "Development reading set" (S_NEG_RULE_CEILING_DEV22.json). 139 rows; undecidable
share 0.180 (cap 0.25); spread test D1 p 0.196, not clustered; D3 keeps 22 items (at least 16); D4 does not apply (the
all-rows scale is neither narrow nor failing H1b). So all rows are the full score of M10 and M4, with the
decidable-rows figure beside it, for B1 and the cloud alike. Card positions holding the most undecidable rows (frozen
section 8, counts and positions only; role S value from S_NEG_RULE_CEILING_DEV22.json, dev22 lines): 25 undecidable
rows of 139, 6 cards with none (positions 11, 14, 22, 26, 28, 31); per card in position order 8:2, 9:2, 11:0, 12:2,
14:0, 15:3, 16:1, 17:1, 18:1, 21:1, 22:0, 23:1, 24:1, 25:3, 26:0, 27:1, 28:0, 30:2, 31:0, 32:1, 33:2, 34:1 (rows per
card 4 7 4 13 7 5 9 11 4 7 7 8 7 5 3 7 4 4 4 5 10 4); the most: positions 15 and 25 (3 of 5 each), then positions 8,
9, 12, 30 and 33 (2 each; the record's own "most" list names 15, 25, 8, 9 and 12); top 10 percent of cards hold 0.240
of them. The lead
writes the four all-rows values (floor, ceiling, BCa bounds) and the undecidable share into RULE_VALUES_DEV22.json
for the health script (section 2.3), with that hand-back's name and SHA-256.

### 2.2 Label-dependent measures M1, M5, M2 and RL (frozen 2.1, 2.2)

Computed by role S with `ndev22_health.py` (external/s05/NEG_DEV22_B1/ndev22_health.py, SHA-256
ed55052164635cec5258408bf901d2a7f446f3220d444affb1abba99c7fa7ee4, the copy placed in lead_to_S\gen\NEG_DEV22_HEALTH
byte-identical; proof external/s05/NEG_DEV22_B1/test_ndev22_health.py, SHA-256 071c61513f2465856863c57c7b969c1d38d63a20a13de7d1318c19acc172c249, 10 of 10 PASS;
request
docs/loop/stages/drafts/REQUEST_ROLE_S_NEG_DEV22_HEALTH.md), free, no model output:

- Label ceiling on the pilot 24 (frozen 2.2): each labeller's round-1 labels from the pooled files of
  S_GENLABEL2_PILOT24_COMBINE.json (opus 6d25c4efa21b0c972b38b56afa9917b3dd7d752bb6734d87ab25d6b37dca35df, haiku
  dc8341ff0be7f237d2a8ee2155d562d3acd0cf5c8e14f20f4f06ae6055d3ec95; full 64-hex values, equal in HEALTH_DEV22.json
  label_files_sha256: the script refuses a prefix) are
  taken as a reader's answers and scored against the card answer through `item_parts` and `FIGURES`, unchanged (RL:
  `red_line_part` agree / on_declared). Declared reading of that path (the frozen file names the path, not the
  mapping): the labels replace each card position's article, proposal and stance, and the persona positions marked
  firm become the red lines; `build_item` gives the labeller's key; the reader's reply is that key (per proposal its
  conflict, stance accept for no_conflict, reject for a conflict on a red line, counter for another conflict, none for
  not_stated; per article its alignment and state; its approach targets), scored on the card's own item and key. The
  lower labeller's figure is the ceiling, the mean beside. 95 percent BCa cluster bootstrap, items as clusters in
  sorted id order, 2000 resamples, seed 20261113. Headline base (D-1091, D-1106): every position in the D-1057 union
  of conditional rows (the four batches' final_labels.json, and any round-1 mark) is removed from the card build and
  so from the labeller's build before `build_item`: the whole conditional row leaves the card's key and the reader's
  reply alike, as the H3 agreement leaves it out and as the scorer's per-row reading subsets the key. The
  all-positions figure (no position removed) is printed beside. Inputs named in full in the FINAL: the SHA-256 of
  each of the four final_labels.json files (HEALTH_DEV22.json conditional_files_sha256, in recorded order:
  3f9ff2e6e8186ef2c259c58cd987d5d0a2a075713928d1535cb8b58b72e078b9,
  94d99ad1e746f328778ad9c1fb1527d493a4143ea862bcdb3d72e2fa3ca1b285,
  2a3ccaa0fa426c984cb196cb26edafff827c845cc8f2d20f64f6b53abef3daa3,
  410104cd406dd813c6fb848245f4c790415a642d37d4b493d227be1efab4b9ef) and of each pilot build folder (the script's
  `builds_sha256`, over the sorted build.json SHA-256 lines of the labelled items; HEALTH_DEV22.json
  pilot_build_folders, three folders: index 0 ef9ccbe100b520112684552c6a0760d697b4345b885d6fc24fd9fec79dacb2c3,
  index 1 a771811360da011c941828f716a6f2188397ebf09ec93a88180142d736a3e6ef, index 2
  217cae4295d2d29bec8d2dda201ccfb619183a9f8df2990e1acafa142c1bbad3). The health script
  records these values but does not compare them: before the score request the lead compares each recorded value in
  HEALTH_DEV22.json with the value named here, and on any difference the score request is not sent. Proof on fixtures:
  labels equal to the card give 1.000 on M1, M5 and M2; labels equal to the card except wrong stances on the
  conditional positions give 1.000 on the headline base and less with every position kept.
- Floors (frozen 2.1) on the pilot 24 and on the dev 22, on their own keys: the best constant answer by the same path
  (M1 the key's conflict classes, M2 the key's alignment classes, M5 and RL accept, counter, reject, ties to the first
  in that order; an RL constant also calls every proposal a conflict, since RL counts only red lines the answer
  extracts: declared). BCa of the best constant re-chosen per resample, as rule_ceiling.py does.
- RL is declared "not assessable on its key" now, before any arm: raw figure only, no scale, no G and no bar, whatever
  its health row shows. Reasons: the pilot field ceiling is 0.745, under 0.80 (companion record); and under this path
  RL's ceiling does not depend on the labels' red-line field once the conflict is right (a holding stance agrees with
  held only when the fate is removed), so it sits at or near the reject constant (on fixtures it equalled the pilot
  floor). Its ceiling and floors are still printed, for information.
- Stated property of M5: under this mapping the reader's stance follows its conflict (accept for no_conflict, reject
  or counter for conflict), so the M5 label ceiling equals the labeller's binary agreement with the card on the
  conflict class (conflict against no_conflict) over the key's two-class rows.

| Measure | Lower labeller | Label ceiling [95% BCa] | Mean of two | Pilot 24 floor [BCa] | Dev 22 floor [BCa] | Range on dev 22 | Narrow bound (2 x half-width) | Narrow on dev 22 |
|---|---|---|---|---|---|---|---|---|
| M1 | haiku | 0.920 [0.856, 0.960] | 0.960 | 0.196 [0.177, 0.217] | 0.212 [0.184, 0.233] | 0.708 | 0.104 | not narrow |
| M5 | haiku | 0.897 [0.815, 0.949] | 0.949 | 0.589 [0.513, 0.667] | 0.591 [0.505, 0.657] | 0.306 | 0.135 | not narrow |
| M2 | haiku | 0.905 [0.767, 0.965] | 0.943 | 0.263 [0.244, 0.277] | 0.246 [0.223, 0.261] | 0.660 | 0.197 | not narrow |
| RL | haiku | 0.857 [0.556, 1.000] | 0.862 | 0.867 [0.571, 1.000] | 0.947 [0.815, 1.000] | -0.090 | 0.444 | narrow |

Source: role S HEALTH_DEV22.json (path <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\NEG_DEV22\HEALTH_DEV22.json,
SHA-256 9e247d57babdca65318a1c39109b0f2224a4716b139e340bbd2b83abf1706132, equal to the value role S reported) and
S_NEG_DEV22_HEALTH.json (health_lines). The narrow test on the
dev 22 uses the carried pilot ceiling and its own pilot half-width (frozen 4: the ceiling's own half-width); the pilot
24 narrow test is printed beside.

### 2.3 Health per measure (frozen section 6), decided here before any arm

| Measure | Kind | H1a (ceiling at least 0.80) | H1b (range at least 0.20) | H2 (not narrow, dev 22) | H3 (feeding fields at the agreement bar, both labellers) | H4 (undecidable at most 0.25) | Healthy | Role |
|---|---|---|---|---|---|---|---|---|
| M1 | label | holds (0.920) | | holds (not narrow) | holds (article, proposal, stance, both labellers) | | yes | bar measure |
| M5 | label | holds (0.897) | | holds (not narrow) | holds (article, proposal, stance, both labellers) | | yes | indicator only |
| M2 | label | holds (0.905) | | holds (not narrow) | holds (article, proposal, stance, both labellers) | | yes | indicator only |
| RL | label | holds (0.857) | | does not hold (narrow, bound 0.444) | does not hold (article, proposal, stance hold; red_line below the bar, both labellers) | | no (health record) | not assessable (declared): raw only, no scale, no G |
| M10 | rule | | holds (0.345) | holds (bound 0.147) | | holds (0.180) | yes | bar measure |
| M4 | rule | | holds (0.262) | holds (bound 0.210) | | holds (0.180) | yes | bar measure |

H3 is read with `agreement` and `at_bar` (kappa at least 0.60, or a single-class field at raw agreement 1.0) of each
labeller's round 1 against the card on the headline positions. The health file is the scorer's input: an unhealthy
measure gets no B1 and cloud check (frozen 6) and is reported indicator only, raw.

## 3. Arms and prompts

- One prompts file for both arms: role S built it with the bound code's `neg_advisor.py build --set <22-item set>
  --form advice --groups b1 --subset <subset>` (ndev22_build.py); `prompts_cloud.json` is a byte copy of the B1 file.
  Prompts file SHA-256: dcc30edbd95e34d992a848181629b94ba6832c026849f0f561ef4f663fdb4eb1 (22 items; NDEV22_HANDBACK.json
  SHA-256 f9446feecc87c37972fb85894a42b368fbe518f761f04074cd1af1476b61650d, role S 29 Nov 23:09, exit 0); smoke file
  867f5281dfe19439414cbd13387fac6afe993a51cef2f93c7242269d7695a614 (4 items); prompts_cloud.json the same SHA-256 as
  the B1 file. Item-id digest 0c59c1f21368f8e289af3f4f69ee999aa9ca94b4199e2f07105540932d00e965 (equal to D-1103).
  Config digest dd37232ffa620feb4e616c7b256fb51dbc9520ae4c7abfaf4cb5047ea4c23405. Token sum 57,940 and maximum 5,643
  against the 24,000 limit.
- Tokenizer limit, stated: the counts were made with Qwen/Qwen2.5-7B-Instruct at revision a09a3545 (six tokenizer and
  config files fetched to the laptop cache on 29 Nov at 23:05 after a first try stopped at the tokenizer step with
  nothing written); the pinned producer is unsloth at revision bdd40416, whose vocab.json equals that base hash. The
  counts are therefore of the same vocabulary, not of the pinned files themselves; the largest prompt (5,643) is far
  under 24,000, so no item is near the limit.
- B1: the bare model, group b1, sealed exposed bundle on a rented A10 (B1-ARM-A), external/s05/NEG_DEV22_B1: request,
  seal, admit, a 4-item smoke, then the 22-item part. Each step under 5 USD (D-708); forecasts seal 0.98, smoke 0.70,
  part 1.40 USD.
- Cloud: `cloud_reference_b1.py run-negotiation` on the same prompts file, external/s05/NEG_DEV22_CLOUD/ncloud_run.py,
  cap 2.00 USD, approval heading "2026-11-29 18:35 +0300", --max-calls 22. Live model id and deprecation check: read
  live from the provider at the run and written into the run's own record, never typed in here. A run the cap stops is
  reported with its answered count and goes through the coverage check below; it is not topped up.
- Shimmer is not read at this step (frozen file section 5). No system runs on a v2val_1 item before the development
  bar is in the companion record (D-1108).

## 4. Settings

- `open_stance_m4` false (config/neg_advisor_dev.json, D-919; launch.py setting_problem, the health script and the
  scorer refuse another value).
- Headline base (D-1091, read by D-1106): the rule that rows the labeller marks conditional stay out of the headline
  figures governs the labeller figures and the carried label ceiling (pilot, 377 of 414 rows). Arm rows are not
  filtered: B1 and the cloud are scored on all rows of the 22 items against the card key, as the rule ceilings were
  (139 rows); the 22 items are not labelled. Limit, stated beside the figures: the scaled M1, M5 and M2 use a ceiling
  built on the pilot's non-conditional rows, while the dev arm figures use all rows.
- Bound commit: fc3ff657 (fc3ff657d1358aedbd8b1a913d330a47c0e439a8, tree c6d1adc3b93d56ccacb7460022021e8b8753ab14), the
  commit the B1 bundle is sealed from and the scorer's tree. Frozen tag: v1.0-beta-freeze (annotated, local, made by
  tools/loop/freeze_tag.py on 30 Nov 02:15). Route gate FREEZE_OK: external/s05/ROUTE_GATE_G_fc3ff657/FREEZE_OK.json
  (SHA-256 652a12afcfb8e85d11bc5efc6933e511591bf0710db480c4084cf99e6442a7a2; 606 checks, 589 PASS checks, 6 skip, the 11
  known reds, evidence 108179294914036d006be2056a67f4e487455698fd202114aa59c345510b7fad). The prompts are built on role
  S's tree at 2a23674d; neg_advisor.py, its prompt config and score_neg_advisor.py are unchanged between 2a23674d and
  fc3ff657, so the prompts' config digest is the bound tree's (intake checks it).
- Recorded factor (FACTORS-A, D-1103): generator versions GEN_API7, GEN_API8, GEN_API9.

## 5. Scoring (each step before the next; no figure read before its step)

One command on role S's side, B1 and the cloud only, no Shimmer file:

    py -3.12 -X utf8 ndev22_score.py --code <bound tree fc3ff657> --set <S\NEG_DEV22\work\sets\dev22>
        --b1 <B1 answers> --cloud <cloud answers> --health <HEALTH_DEV22.json>
        --expect-prompts-sha256 dcc30edbd95e34d992a848181629b94ba6832c026849f0f561ef4f663fdb4eb1
        --expect-ids-sha256 0c59c1f21368f8e289af3f4f69ee999aa9ca94b4199e2f07105540932d00e965 --work <W> --out <SCORE.json>

Scorer: external/s05/NEG_DEV22_B1/ndev22_score.py, SHA-256 299469d69157ddafc80b206a93991af77be6d544e89d9c3401cdd1a35b69ffa3. Proof:
external/s05/NEG_DEV22_B1/test_ndev22_score.py, SHA-256 a84e556f4eec3492a11832914aa0d8883fb7015c4844bf95316f14343ac1f3e3, 8 of 8 PASS on invented builds, keys
and replies built in a temp folder (it uses make_fixtures of test_ndev22_health.py): a strong cloud gives bars on M1,
M10 and M4 with report() rows equal to item_parts rows and RL not assessable; a weaker cloud no bar; 24 percent of
cloud rows missing, or no cloud reply, makes every measure inconclusive with no bar (exit 4) and the cloud writes no
figure, only "no score: <reason>"; a wrong prompts or item digest exit 2; a broken known sample exit 5; a wrapper
report with no per-item rows of a scored arm stops (exit 2). Both answers files are read by tools/reread_replies.py through `neg_advisor.py texts`
on role S's side (schema and prompts digest checked). Its order:

1. NEG-READING-A known sample first: `neg_reading_check.require_reading` on the bound tree's
   config/neg_reading_sample.json; a failure stops with no score (exit 5). The same check runs before every B1 launch
   (NEG_DEV22_B1 reading_check.py).
2. D-871 coverage first: per arm one row per scored proposal (a stance, or its miss reason), checked by
   `tools/coverage_check.py` unchanged; above 5 percent not answered, that arm gets no score (the reason is written).
3. The wrapper `neg_reading_check.checked_report` (report() behind the reading check and the oddity alarm, 2000
   resamples): an arm with more than half not answered for a reading reason is "okuma hatasi olabilir" and gets no
   score. Its per-item rows must equal the scorer's own `item_parts` rows (checked; else stop). Any other refusal of
   the wrapper (in practice the oddity alarm on both arms) is counted the same way on both arms: both get
   "okuma hatasi olabilir" and no score (the conservative reading, declared here).
4. If either arm has no score, every measure is inconclusive and no bar is written (exit 4). The arm with no score
   writes no raw figure, scaled figure or chance p: only "no score: <reason>" (its coverage count, the reason, stays);
   the other arm's raw figures are shown, labelled, with no paired p against the arm with no score. A scored arm with
   no per-item rows in the wrapper's report stops the scoring (exit 2), nothing written.
5. Figures by `tools/score_neg_advisor.py` (`item_parts`, `FIGURES`, unchanged) on all rows, per arm: estimate, 95
   percent BCa cluster bootstrap (`tools/score_negotiation.py` `bca`, items as clusters, 2000 resamples, seed 20261113,
   both given explicitly), half-width, the share of undefined resamples, and, for a healthy scaled measure, the scaled
   score and scaled half-width (frozen 3).
6. Beside every label figure: the D-872 chance test (`tools/chance_test.py` `permutation_p`, 10,000 shuffles, seed
   20261121) on per-row labels read by `item_parts` one proposal or alignment cell at a time (the rows are checked to
   add up to the item rows), and the paired sign-flip p of the cloud against B1 (`chance_test.paired_p`), information
   only, never the bar test. M7p, M7r and M8 are shares of sums with no label shuffle: no chance p, said so.
7. G = cloud - B1 on the raw figure, two-sided 95 percent paired BCa (each item's two arms resampled together, all 22
   items; declared reading of frozen 5.1 "items present in both arms": every one of the 22 items is present in both
   arms, a missing reply counted as a no-answer row, never a dropped item), 2000 resamples, seed
   20261113, with its undefined share.

## 6. Verdicts (frozen file section 5, by rule)

- G and bar_S apply to the bar measures this file scales: M1, M10 and M4, each only when healthy (section 2.3).
- If the G interval includes zero, or G is not above zero: no bar for that measure; it stays indicator only, and the
  verdict is written "inconclusive". Inconclusive is an allowed and final verdict for this reading.
- If either scaled value S(B1) or S(cloud) is undefined, there is no bar for that measure: "inconclusive"
  (ndev22_score.py writes no bar with an empty bar_S).
- Otherwise bar_S = S(B1) + 0.5 x (S(cloud) - S(B1)) on the scaled figure, with v2dev_1's 22-item floor and ceiling
  of section 2 (M1: the dev 22 floor and the carried label ceiling; M10, M4: the rule values), carried to validation
  in scaled points (frozen 5.3).
- M2 and M5 are not bar figures (`BAR_FIGURES`): when healthy their scaled figures, G and the half-gap are computed
  and reported as indicator only (frozen 5.7), never a bar. RL is declared not assessable (section 2.2): raw only, no
  scale, no G.
- M1m, M7p, M7r and M8 keep their own fixed lines (frozen 5.7: M1m line 1, 0.60 with the conflict-class floor; M7r
  0.80; M7p 0.70; M8 1.0) and are reported raw with their intervals, not scaled and with no G or bar from this file.
- Frozen 5.8: per-class rows of M10 (movable and settled F1) and M4 (hit rate per fate kept, changed, removed) are
  reported beside the figures and do not gate; the conflict-class F1 of M1 and of M1m is reported against its 0.60
  floor (line 1), per arm.
- The later claim needs both conditions (frozen 5.4): the D-842 form in raw units (0.10, `BAR_MARGIN`) and the
  half-gap bar. Where the D-842 sides are read (D-1105): "at least 0.10 above B1" against B1's development figure
  from this reading (B1's v2val_1 reading, when it exists, is reported beside); "at most 0.10 below the cloud" against
  the cloud's validation figure on v2val_1 (D-1105, cap 4.00 USD), not this development figure. Shimmer's figure is
  its validation figure. Neither side is read here: this reading sets G and bar_S only.
- A measure that is unhealthy gets no B1 and cloud check and is reported indicator only, raw.

| Measure | B1 raw [BCa] | Cloud raw [BCa] | G [paired BCa] | Verdict | bar_S |
|---|---|---|---|---|---|
| M1, M10, M4 (bar); M2, M5, RL (indicator) | after scoring | after scoring | after scoring | after scoring | bar measures only |

The table is filled in the companion record after scoring (section 8), never in this file.

## 7. Money (D-708, D-1101, D-1112, D-1113)

Rented: seal 0.98, smoke 0.70, part 1.40 USD forecast (step_cost.py, A10 1.29 USD an hour, inventory 29 Nov 16:56 UTC),
each under the 5 USD step pre-approval. Cloud: cap 2.00 USD (D-1101), approval heading "2026-11-29 18:35 +0300"
(FOR_SECKIN 29 Nov 18:35, the operator's yes, development items only), --max-calls 22; forecast from the token sum
(input at 5.0 and output at 25.0 USD per million tokens): input 57,940 tokens with a 1.25 margin for the other
tokenizer, about 0.36 USD; output at most 22 x 2,048 = 45,056 tokens, at most 1.13 USD; worst case about 1.49 USD,
under the 2.00 cap.

Pre-run conditions for the cloud step (D-1113), checked by the lead right before the intent is opened, each read again
from the spend record at that time:

- API total: the spend so far (30.89 USD after the four GEN_LABEL2 batches, D-1102, at drafting) plus the 2.00 cap
  stays within the 120 USD ceiling (D-1112), from credit already on the account.
- Organisation monthly limit, 100 USD, reset 1 Dec 2026 03:00 Istanbul: the November figure in the spend store plus
  the 2.00 cap (30.89 + 2.00 = 32.89 at drafting) must stay under 100 if the run could fall before the reset; if it
  could pass 100, the step is held until after the reset, or the lead asks in FOR_SECKIN. Other steps planned before
  the reset (validation generation and labelling) are added to the November figure first.
- Provider balance: if the credit on the account is under the step cap (2.00 USD), or any top-up, auto-reload or
  raised limit would be needed, the lead stops and asks in FOR_SECKIN; the lead never tops up or changes a provider
  setting.

## 8. Outputs

Written into the companion record with no change to the frozen file's rules (frozen section 9 step 5), from role S's
SCORE.json (path and SHA-256):

- per arm with a score, and measure: the raw figure with its BCa interval and half-width; for a healthy scaled measure the scaled
  score and scaled half-width; the chance p (and the paired sign-flip p, information only); the coverage result
  (answered share, verdict); for an arm with no score only "no score: <reason>" and its coverage count; the
  reading-check result and any oddity alarm; the undefined-resample share;
- per healthy bar measure: G with its paired interval and undefined share, the verdict, and bar_S where a bar holds;
- per class: M10 movable and settled F1, M4 hit rate per fate, the M1 and M1m conflict-class F1 against 0.60;
- the fixed-line figures M1m, M7p, M7r, M8 raw beside their lines.

## 9. Limits

- Made-up items (sampler v2 cards, Claude API generator), development only, never a final test.
- Claude family across the generator (Claude API, D-1013), the labellers (Opus and Haiku, D-1013) and the cloud arm:
  the cloud's figure may gain from that shared family; stated beside every cloud figure.
- The 22 items are the survivors of assembly (2 of 2, 5 of 6, 15 of 18), not a random draw of v2dev_1; positions 7 and
  10 were provider-refused and never generated. Any figure here holds for that subset only.
- n = 22: intervals are wide; "inconclusive" is likely on some measures and is final.
- B1 and the cloud are read here on development items; the D-842 "below cloud" side is read later against the
  cloud's validation figure on v2val_1 (D-1105), and the "above B1" side against this development B1 figure. Raw
  figures from two sets with different floors and ceilings are not on the same items; every report says so.
- The label ceiling is the pilot's 24 items, carried here (frozen file section 2.2), through the declared reader
  mapping of section 2.2; the RL ceiling under that mapping is bound to the fates (section 2.2).
- The token counts are of the base tokenizer with the pinned producer's vocabulary, not of the pinned files (section 3).

## 10. Changes in this revision (30 November 2026)

1. Header: D-1105 and D-1108 cited (with D-1106, D-1112, D-1113); what this reading sets (G and bar_S only) stated.
2. Section 6 and the limits: the D-842 "below cloud" side now read against the validation cloud figure (D-1105); the
   "above B1" side against B1's development figure; the old "against these development figures" line and its limit
   line replaced (finding A).
3. Section 2 split into 2.1 (M10, M4), 2.2 (M1, M5, M2, RL: label ceiling of the lower labeller through item_parts with
   its BCa interval, mean, pilot and dev 22 floors) and 2.3 (health table H1a to H4 per measure), all before any arm;
   the role S request and the health script added (finding B).
4. Section 5: the B1-and-cloud-only scorer ndev22_score.py with its order, explicit 2000 resamples and seed 20261113,
   the two-sided paired interval on G, coverage first, the known sample first, chance test beside, undefined share,
   no score on either arm making every measure inconclusive; its SHA-256 (finding C).
5. Section 6: G and bar_S for M1, M10, M4 only; M2, M5, RL indicator only; M1m, M7p, M7r, M8 on their fixed lines, raw;
   frozen 5.8 per-class rows and the conflict-class floor (finding D).
6. Full 64-hex values for the item-id digest, the hand-back, prompts and smoke files, the three generation sources and
   the frozen file; S_NEG_RULE_CEILING_DEV22.json left as a lead-filled value (finding E).
7. Section 2.1: the rule_ceiling.py versions found and diffed (finding F).
8. Section 7: the D-1113 conditions; section 2.1: the undecidable-row positions as a role S value; section 8: the
   outputs beside each figure; section 5: the paired sign-flip named information only; section 3 and limits: the
   tokenizer limit (finding G).

Second revision (30 November 2026, after two more blind reviews, both NOT-OK; the label-to-reply mapping and the RL
constant accepted, "a conditional position keeps the card values" rejected):

9. Section 2.2 and ndev22_health.py: every conditional position is removed from the card build and from the
   labeller's build before `build_item`, so the whole conditional row leaves the key and the reply alike (D-1091).
10. Section 5 step 4, section 8 and ndev22_score.py: an arm with no score writes no raw figure, scaled figure or chance
    p, only "no score: <reason>"; no paired p is computed against it.
11. ndev22_score.py: a scored arm with no per-item rows in the wrapper's report stops the scoring.
12. ndev22_health.py: the label files' SHA-256 must be the full 64 hex (a prefix is refused); the health file now
    records the SHA-256 of each conditional file and a digest per pilot build folder; the FINAL names them in full
    (section 2.2).
13. Header: "except as D-1105 and D-1108 decide (the operator's decisions)".
14. Section 5 step 7: "all 22 items, a missing reply counted as a no-answer row" named a declared reading of frozen 5.1.
15. Section 2.2, 2.3 and 6: RL declared "not assessable" now, raw only, no scale and no G whatever its health shows
    (both scripts hold it); the M5 ceiling stated to equal the binary conflict-class agreement under the mapping.
16. Proof scripts beside the tools, each building its own fixtures in a temp folder: test_ndev22_health.py (9 cases,
    with a conditional position out of both sides and a short label hash refused) and test_ndev22_score.py (8 cases,
    with an arm with no score writing no figure and a missing per-item block stopping), named with their SHA-256.
17. Wording: "589 PASS checks", "given explicitly".
18. Third blind review (OK, four low points), closed by the lead: a bar needs both scaled values, else "inconclusive" (ndev22_score.py, new SHA-256 299469d6..., 8 of 8 PASS on fixtures again); the lead compares the recorded label and build hashes in HEALTH_DEV22.json with the named values before the score request; any other wrapper refusal counts on both arms as "okuma hatasi olabilir" (declared).
19. Table 2.3: the "Healthy" cell of RL is the health record's reading only; its role stays "not assessable" whatever that cell shows.
20. Role S health run refused the real pooled label file (its reader guessed a form no writer made; nothing written). The reader now takes only the form combine_agreement.py writes (schema gen-label2-pilot24-round1-labels-v1, a labels list of item_id, position_id, label) and refuses any other; ndev22_health.py now ed550521..., test_ndev22_health.py 071c6151... (10 of 10 PASS, a new case refuses another form); test_ndev22_score.py 8 of 8 PASS. No figure was produced by the refused run.

Finalisation (30 November 2026):

21. Values filled, and only values, from these records (counts, figures and digests; no item text). From
    S_NEG_RULE_CEILING_DEV22.json (SHA-256 296f938d..., computed by sha256sum of the exact file): its own SHA-256 (section
    1) and the undecidable-row counts and positions (section 2.1). From S_GENLABEL2_PILOT24_COMBINE.json label_files:
    the two full pooled label file SHA-256 values (section 2.2), found equal to HEALTH_DEV22.json label_files_sha256. From
    HEALTH_DEV22.json (SHA-256 9e247d57..., computed, equal to the value role S reported): the four final_labels.json
    SHA-256 values, the three pilot build folder digests, table 2.2 (ceilings, means, floors, ranges, narrow bounds) and
    the H1a, H2, H3 and Healthy cells of table 2.3, cross-read with the health_lines of S_NEG_DEV22_HEALTH.json (all
    figures agree to three decimals). The HEALTH_DEV22.json path and SHA-256 are named in section 2.2. RL keeps its
    declared role "not assessable" whatever its Healthy cell shows. The header and title now read FINAL.
