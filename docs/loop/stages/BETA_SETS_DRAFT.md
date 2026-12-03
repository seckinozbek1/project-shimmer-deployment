# Beta sets: design draft for the validation set (80) and the pilot set (40)

Draft, 26 November 2026 (D-973, gap check 6 item 4). It is not a pre-registration and binds nothing until a decision adopts it, commits it with its hash and the config change, and names it in BETA_PREREG.md before any item of these sets exists. No item of either set exists, and no card has been drawn for them. The figures below come from BETA_PREREG.md sections 4 and 5 and from config/neg_synth.json as it stands (hash 9dd8ae3f...). config/neg_synth.json is not changed by this draft, because a change now would alter the rule hash that the generation trial's pre-registration names.

## 1. What the pre-registration already fixes

- Validation: 80 items, at least 20 per party structure, both record kinds, one frozen set, one look per round.
- Pilot: 40 items, opened once, then it joins development.
- No negotiation final test; synthetic items are never called final or untouched (`refused_purposes` already refuses final, test and final_test).
- Every set already read is development: dev_1 to dev_3, validation and validation_strata, the pilots, c4val_1, c4pilot_1, r2val_1, r2pilot_1, and gen_trial_1 once it is read. So the beta sets are new declarations, drawn from fresh seed ranges.
- Generator: OLMo, or Granite 8B if the generation trial's first-pass rate is below 0.70. Labeller: OLMo in a separate blind sealed pass.

## 2. Proposed declarations (to add to `split.sets` when adopted)

| name | purpose | target | strata | drawn | offset |
|---|---|---|---|---|---|
| beta_val_1 | validation | 80 | three_or_more 20, two_singles 20, teams 20, one_vs_coalition 20 | 240 | 40000 |
| beta_pilot_1 | pilot | 40 | none (plain draw) | 120 | 50000 |

- Drawn: about 3 cards per kept item, the ratio BETA_PREREG section 5 uses for its card budget. This is to be re-read from the trial's first-pass rate once one exists, and fixed before the draw.
- The strata rule, record-kind alternation, seed scheme and screens are the existing ones (`strata_rule`, `record_kinds`, `screens`). A structure never borrows from another.
- The ranges 40000 to 40239 and 50000 to 50119 overlap no declared set (the highest now is gen_trial_1 at 30000 to 30047).
- Each is a plain set, not a fix's set and not a top-up.

## 3. Order and cost (forecasts to be priced by STEP-COST-A before launch)

1. The generation trial reads a first-pass rate (held at the money floor, D-972).
2. The adoption decision: this draft plus the config change and its new hash; BETA_PREREG.md names both before the draw.
3. Role S draws the cards. Generation runs in parts that each stay under 5 USD. At the trial's forecast (2.68 USD for 24 prompts, about 0.11 per prompt), 360 prompts is about 40 USD, in about 9 parts.
4. The labelling pass (OLMo, separate sealed pass) runs in parts of the same size.
5. Then the screens, the leakage check against all development material, the freeze and the hashes.
- Money (26 Nov 13:10, cap 500 by D-978): about 86.8 left against a floor of about 70.5 to 73.9 (D-981), so the sets fit only if they cost about what BETA_TABLE row 31 says (8 to 15 USD with labelling). The 40 USD above is an upper reading: its 0.11 USD per prompt carries each launch's fixed boot and seal time, so the real per-item cost is priced from the trial's ledger rows before any draw. Under 22:30 item 11 the sets are built only as money allows, first measurements first. The plan and the extra money needed go on record; nothing is launched from this draft.

## 4. Open questions for two Opus agents (not decided here)

1. The key check (BETA_PREREG section 1) needs a development sample of about 40 items before any beta measurement. Should it be beta_pilot_1 itself, or gen_trial_1 plus a draw from development? Using the pilot for the key check reads its labels before its one look.
2. Should the validation set split into parts for rounds of iteration (as D-843 split the old validation set), or be read once per round whole?
3. The ratio of 3 drawn per kept item, before or after the trial's rate is known.
