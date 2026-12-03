# passage_pair threshold: plan (draft, 3 December 2026)

Written by a read-only planning helper for the lead. Sources: docs/loop/DECISIONS.md, config/semantic_thresholds.json,
config/passage_pairs.json, scripts/choice_decision.py, scripts/passage_pairs.py, scripts/pipeline.py (Grep only),
benchmark/adapters/common/records.py and mapping.py, benchmark/adapters/contradoc/adapter.py, scripts/verify_session1.py,
scripts/choice_decision_checks.py, config/shimmer_system.json, config/factor_record.json. No run output, key, input or
role folder was opened. Nothing here is a figure on any set.

Trigger: the Result line of 2026-12-03 01:53 (ContraDoc near-copy N 20 root cause, D-1272 track 2): choice_decision has no
passage_pair entry, so every pair decision is UNSETTLED (no_threshold), nothing is kept, CONV-CDOC-01 cannot FLAG.
Fix (1) proposed there: declare a passage_pair threshold measured on development records.

## (a) How cell_claim was measured and declared

- D-870 (21 Nov 02:41): rule written before any figure. Development set DEV_scitab_rerun half A (15 tables, 47 claims,
  saved answer probabilities). Grid 0.34, 0.40, 0.45 ... 0.95 fixed first. At each value a saved decision whose top
  answer reaches it is settled (choice_decision.settle) and classed as the step does; choice: highest development
  2-class macro-F1, ties to the highest value. Result 0.40.
- D-896 / D-897: the not-enough-info floor 0.70 by its own written-first rule.
- D-908 (21 Nov 11:04): lane/sweep-c02 (3f8eb888, merged 46940743) wrote cell_claim 0.40 and the floor into
  config/semantic_thresholds.json with a `_cell_claim_note` (label "chosen post hoc on development records in the
  alpha", source_decision, development_set, rule, development_figures, error_rate_on_development). It recorded "Bound
  files changed: the next freeze re-seals". The grid pick was Python in role B's scorer (nei_rule.py choose, D-911
  item 3); no tools/ script in this repo holds it.
- No amendment was used: the value is a lead decision (calibration factor under FACTORS-A; config/factor_record.json
  lists config/semantic_thresholds.json under "calibration").

## The key finding: a passage_pair value was already measured by this method

- D-887 (21 Nov 07:09) wrote the ContraDoc rule before any run: the same grid; each order settled by
  choice_decision.settle; a pair kept when both orders are FLAG; a document with a kept pair is contradictory; choice:
  highest development accuracy (v2_primary), ties to the highest value; data: the 15 development documents (D set,
  half A of G1).
- DEV_contradoc_decision parts D1 and D2 ran in decision form (D-909; DECISIONS.md line about 8979: 15 entries, one with
  workload exit 2 counted as not kept), delivered to role B's dev_cd folder with DEV_PAIRS.json (D-912, D-913).
- D-918 (21 Nov 15:07): role B's scorer task wrote PAIR_THRESHOLD.json before any untouched output: 15 documents,
  600 pairs; 7 of 15 correct from 0.34 to 0.65, 8 of 15 from 0.70 to 0.95; ties to the highest: **0.95**, development
  accuracy 0.533. It was then applied post hoc to UNT_contradoc_d (D-920, the 8-document reading).
- It was never written into config (D-910 said it should be, "written into config before the freeze"; the freezes
  applied it in the scorer only). So the beta and NEWPOOLS runs at e9cccd28 shipped with no value. Ratchet round 1
  (8e661588, NEWPOOLS_PREREG section 23) tried passage_pair 0.5 on 4 development documents; D-1139 voided its ContraDoc
  figures (reader label mismatch).

## (b) Which sets hold saved pair decisions with probabilities

| Set | Role per records | Use for the threshold |
|---|---|---|
| DEV_contradoc_decision D1, D2 (15 docs, 600 pairs) | development (D-887, D-909, D-918) | yes: the D-918 value comes from it |
| Ratchet R1, R1b, R2 and their e9cccd28 base (4 ContraDoc docs) | development (NEWPOOLS s23, D-1139) | too small; at most a side line |
| QUICK subset (40 docs) | seen, scored as a test reading (D-885) | no |
| UNT_contradoc_d (8 docs, 6 groups) | untouched, read once (D-920 rule; result line after D-921) | no |
| contradoc_val34 (34 docs) | beta validation, scored (Result line 1 Dec 07:58) | no |
| NEWPOOLS fresh60 (np_cd, 60 docs) | labelled development-side, but read and used for the D-1150 selection | no |
| CD_FRESH_60 first20 (the near-copy N 20) | test reading under CONTRADOC_FRESH_PREREG (D-1195, D-1246) | no, by the fix's own terms |
| CD_FRESH_60 documents 41 to 60 | untouched (D-1211) | no: candidates for D-1273 |
| DEV_contradoc_full (55), DEV_contradoc15 | reply form, no probabilities (pre D-887) | not usable |

Any re-reading of saved pair decisions needs the per-document gold (DEV_PAIRS.json, key-derived) and the run outputs,
so it is role B's work (keys and outputs stay in role B's folder; counts and the chosen value come back). Declaring the
D-918 value as recorded needs no reading at all.

## (c) Code: what happens once a value exists

- scripts/passage_pairs.py needs no product change. With threshold_of(config) not None, `review` passes the value to
  call_choice, each order settles in-run, and a pair whose both orders are FLAG becomes `record(...)`: item_id
  pair-<rule>-<i>-<j>, relation "contradiction", record_verdict "irregular", rule_id, unit_id, quote (passage A), quote_b
  (passage B), explanation "", judged_path, source_rule_id when the registry gives one, compared_unit_id across units.
  paired_review.judged_item_refusal holds both quotes to their units; mark_screened adds text_screened true (a text
  relation); pipeline.py adds it to items_by_agent and writes the reply outcome not_promoted (HONEST-OUTPUT-A).
- benchmark records.is_typed_record: relation "contradiction" is in TEXT_RELATIONS, text_screened is true, and
  record_verdict is present, so it is typed. mapping.classify: the item's source_rule_id equals CONV-CDOC-01 (the
  operator id kept as category), verdict irregular, the ContraDoc SPEC sets no absence_flag, so the class is FLAG
  ("contradictory"). The quote-checked reader (quote_read.py, typed records with quotes) would also see these records,
  which bears on D-1246.
- Gate code that must change (checks, not product): scripts/choice_decision_checks.py `observe_no_threshold` expects
  the shipped cd.threshold("passage_pair") to be None (check 325, already a known red), and `observe_no_measure`
  (check 546) patches only load_config, so with a shipped value it sees threshold 0.95 and kept pairs, and fails. Both
  must read a fixture thresholds file with no passage_pair (patch choice_decision.THRESHOLDS_PATH or cd.threshold),
  neutralise, fail, restore, pass. Then run 324, 325, 326, 546, 696, 809, 814 and the cell checks alone in a worktree.
- Hygiene: config/passage_pairs.json form_note ("semantic_thresholds.json holds no passage_pair value"), check 546's
  docstring, docs/CLAUDE_REFERENCE.md #choice-a and #pairs-a wording, tools/contradoc_leaning.py and
  tools/coverage_check.py (their post hoc threshold line becomes the shipped one; say so), README if it states the
  missing threshold, docs/fix/OPEN_ITEMS.md.

## (d) Binding, sealing, amendment

- config/semantic_thresholds.json is in the project tree a bundle carries and is the "calibration" factor. A change is a
  new commit: every sealed bundle at e9cccd28 (including CD_FRESH_60's seal) keeps the old behaviour and cannot carry
  the fix; a sealed reading needs a re-seal at the new commit (CONTROLLER-BINDING, D-908 precedent). Development and
  D-1273 runs on the light path (rule 18) run from the new bound commit and need fresh staging (STAGE-A), no re-seal.
- config/shimmer_system.json pins quote_read.py only; this change does not touch it, nor the frozen baseline (e9cccd28
  keeps no new run). The pipeline arm of quote-checked Shimmer moves to the new commit and is labelled "after the fix"
  (D-1245). If the D-1272 reader branch is merged too, D-1275's addenda apply separately.
- No constitution amendment: D-870/D-908 declared cell_claim by a lead decision line. Record a D line naming D-887 and
  D-918 as the source, and the FACTORS-A factor.

## (e) Steps

1. Lead, 0 USD: confirm that the pair question at the fix commit equals the one that produced the D1/D2 records:
   config/passage_pairs.json decision block (template, answers, surfaces), the agent and model the pair step uses
   (config/agent_registry.json, JUDGE-AGENT-A), and choice_decision.settle. Compare 01ae4f9f/dab39cc4 to the lead tip
   with git show, no run. Equal: go to step 2. Not equal: D-918 does not transfer; see blocker.
2. Lead writes the decision line before any further figure: passage_pair 0.95 from D-918, rule D-887, label "chosen
   post hoc on development records in the alpha (D-887, D-918)", development figures as D-918 records them, the
   limitation (8 of 15, only 2 documents detected, accuracy plateau 0.70 to 0.95).
3. Helper on a lane, 0 USD: add `passage_pair: 0.95` and `_passage_pair_note` (same keys as `_cell_claim_note`); fix
   the two check observations to a fixture file; hygiene list in (c). One Opus check of the diff.
4. Gate checks listed in (c) alone in the lane worktree (never the laptop full gate); merge; new bound commit.
5. Optional, role B, 0 USD: confirm from PAIR_THRESHOLD.json that the shipped settle on the D1/D2 records gives the
   recorded per-value counts at 0.95 (counts only, like D-909's C02 replay). Also optional, labelled "on the same
   items, after the fix", never choosing anything: the N 20 saved decisions read at 0.95.
6. Full gate on a rented machine only when a sealed reading needs it (about 2.5 USD); not needed for light-path runs.

Cost: steps 1 to 5 are 0 USD. No new model call.

## (f) D-1273 paid new-document run

- It must run from the step 4 commit (threshold in config, checks green), staged fresh for the light path; its
  prereg names that commit, the config SHA-256, the value 0.95 and its source D-918, written before any reply.
- Documents: never the 20 read ones nor any set in (b) marked no; the records say no clean ContraDoc documents remain
  (D-1184), so the candidates are CD_FRESH_60 documents 41 to 60 and undrawn near-copies, with that limitation stated.
  The CD_FRESH_60 seal at e9cccd28 cannot be reused for the B3 arm.
- Fixes (2) to (5) of the root cause, if chosen after Fable's reading, go into the same commit before the prereg, or
  the run measures the threshold alone; say which.

## Blocker

- If step 1 finds the pair template or the judging model changed since the D1/D2 records, D-918's value is not valid
  for the current pipeline and no saved development records at the current commit exist in sufficient number (4
  ratchet documents). A new development run on the 15 D documents would cost about 6 USD (D-909 forecast 6.15), which
  does not fit beside D-1273 and the live session under the 750 limit (about 744 planned, D-1269). That would need
  Seckin's choice or a smaller D-1273 N.
- The value is weak on its own: at 0.95 only 2 of 15 development documents were detected. It removes the structural
  zero, not the judge's weakness (pattern P1, 6 of 16).
