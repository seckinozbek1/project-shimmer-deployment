# #312 counterfactual step: dated addendum to the pilot pre-registration (DRAFT, not in force)

Status: DRAFT written 12 December 2026 for 13 December, by a build lane. It is in force only when Seckin says yes and
the lead commits it as a dated addendum before any #312 reply exists. It changes nothing in
docs/loop/stages/CF312_PILOT_PREREG_20261202.md (commit b8a8e52d); that file stays the base text and this file only
replaces what the lines below name. Rules, in order of rank: docs/loop/RULES_20261201.md; this addendum; the pilot
prereg. Plan reference: output/beta_plan/BETA_PLAN_V2_20261212.md section 7B (step built behind a switch; one extra arm
on the existing negotiation development items; bar written first; no outcome claim; small n).

Label on every figure and table line, unchanged: "pilot; second look at the validation set; off arm from another
session and commit (FACTORS-A)".

## 1. What changed since b8a8e52d

1. The step is carried onto the lead tip. Commit e0916ed3 on this branch re-applies cf312/build 6adabfbb on cfbe24fe
   (the merge conflicts with the strategy_line change resolved: `parse_advice` and `advice_schema` take `counterfactual`
   after `strategy`). The pilot prereg's "carry three files onto attempt 4's bound commit" is replaced by: the one commit both
   arms run on is this branch's tip (the step's files, `load_prompts` holding a file's marks to the switch, and check 856);
   its SHA-256 digests: TO_FILL.
2. One new refusal: a group named in config/neg_advisor_counterfactual.json that also has `position_checks` on is
   refused at build and at load (the position step re-reads the reply without the step's field). Check 3.8 of
   tools/neg_counterfactual_advice_checks.py. The step still runs under the plain method only.
3. Where it runs: the Lambda route is retired (D-1429, D-1433). The run line of pilot prereg section 4 (light_run.py,
   gpu_1x_a10, Lambda hold and guard figures) is replaced by the RunPod path of the workload spec draft
   docs/loop/stages/drafts/B_COUNTERFACTUAL_WORKLOAD_SPEC_20261213.md. Every RunPod run that costs money waits for
   Seckin's yes (D-1442); this draft is not that yes.
4. The arms are replaced by section 3 (D-1577). The threshold table of section 6 adds the 12-item row to the pilot
   prereg's section 7. Everything else in the pilot prereg (nested seeded order, scoring, section 8 words, section 9
   limits) stands.

## 2. Question (unchanged in substance)

Does the step change the reasons without hurting the labels? (a) it is written and well formed; (b) it costs time;
(c) it moves the scored measures of quote-checked Shimmer on the same items. No outcome claim; a pilot of 8 items.

## 3. Arms (lead decision D-1577; replaces the off-arm rule of the pilot prereg section 2)

| Arm | What it is |
|---|---|
| Off | quote-checked Shimmer (system_advice, system_audit, then the quote rule with B1 by neg_quote_compose.py), the switch off, run fresh |
| On | the same arm with `enabled` true in config/neg_advisor_counterfactual.json for `system_advice` only, run fresh |

- Both arms run fresh in the same pod, on the same commit and the same config, on the same items; they differ only in
  the counterfactual switch (a dated line in the config file turns it on for the on arm's prompts file). The two
  prompts files are built from one set and one config, differ only in the marked system_advice prompts, and each is
  loaded under the switch state it was built under (`load_prompts` refuses a mismatch). B1 is run once and its replies
  are shared by both compositions, the same bytes (the switch names `system_advice` alone, check 4.3). Retries:
  rule 21 point 4, no model call retried.
- `position_checks` is off in both arms, because the step refuses to run with it on (the position step re-reads the
  reply without the step's field). This is a stated limit: the result says nothing about the coherent variant
  (position_checks on) that attempt 4's later forms use.
- Attempt 4's quote-checked Shimmer figure on the same items is given beside, as description only: another run,
  commit and session, never the off arm, never in a test, labelled "attempt 4, another run (FACTORS-A)".
- FACTORS-A: the two arms differ in the step alone (instruction line, mark, schema field), as one pod, one commit, one
  config, one decoding policy and one card are shared. Residual run-to-run difference of two decodes of the same
  prompt is not proved zero and is said beside every figure.

## 4. Items (ids only)

Pool: attempt 4's 40 v2val_1 development items, 10 per party structure. Order: tools/cf312_order.py with seed 20261202
(SHA-256 of "20261202:<item_id>" ascending within each structure), run by role S on its own id and structure list;
the lead sees counts and digests only. Base size 2 per structure, 8 items (3 per structure, 12 items, only if the cost
cap admits it). Item ids: TO_FILL by role S's order record (ids SHA-256 of the 40, of the 8, of the 12). No held-out
item is in the pool; no key is opened.

## 5. Measures

Per arm, on the chosen items, by rules 20 and 21 (benchmark/baselines/budgeted_score.py): C, W, A, F; BA = C / (N -
min(A, 0.05 N)); coverage, selective accuracy, escalation rate, strict accuracy, format failure rate, with the
full-coverage figure beside every arm. Measures M1, M4, M10 as in the pilot prereg section 6. The step's own counts
(exact): `if_rejected` written on k of n proposal entries; well formed on j of n; empty or cut at 300 characters;
"not on record" count; replies at the allowance; per-item time added (median, maximum), refused when the card types
differ (FACTORS-A). The `if_rejected` text is model-written, never scored, never promoted, never read as a result.

## 6. Bar (fixed here, before any figure)

Method: exact two-sided sign test (binomial, p 0.5, alpha 0.05) on discordant items (an item is discordant on a
measure when its on-arm share of correct rows differs from its off-arm share; ties drop). At 8 items the smallest
shown split is 6 to 0 (p 0.031); 5 to 0 gives 0.0625 and shows nothing.

Thresholds, both written now (exact two-sided binomial, p 0.5, alpha 0.05; discordant items only, ties drop):

| Size | Splits that show a difference (on up to off down) | Splits that show nothing |
|---|---|---|
| 8 items | 6 to 0, 7 to 0, 8 to 0 | 5 to 0 (p 0.0625), 7 to 1 (p 0.0703), anything closer |
| 12 items | 6 to 0, 7 to 0, 8 to 0, 9 to 0, 10 to 0, 11 to 0, 12 to 0; 8 to 1, 9 to 1, 10 to 1, 11 to 1; 10 to 2 | 5 to 0, 7 to 1 (p 0.0703), 8 to 2 (p 0.109), 9 to 2 (p 0.0654), 9 to 3 (p 0.146), anything closer |

The size is fixed once at the launch from the cost cap, before any figure; a 12-item run reads against the 12-item row
only. The words of section 6 below apply with "all of them up" read as "a split in the shown rows of the size's
line, up" (and "lower" the same, down).

- Labels not hurt (the no-harm bar): on and off labels are called "not hurt" when no measure shows a split of the size's table
  moving down with the step, and the on arm has no more format failures than the off arm. Otherwise the line
  reads "labels lower with the step on these items" or "more format failures with the step (on n, off m)".
- Reasons changed: read only from the step's own counts of section 5 (written, well formed, "not on record" share).
  There is no quality score for the reason text and none is made.
- Words (pilot prereg section 8; the split rule is the table above): "pilot: higher with the step on these items, not a
  claim" (a shown split, up); "pilot: lower with the step on these items" (a shown split, down); otherwise "no
  difference shown (a pilot of 8 items can show only 6 of 8 items moving one way)" (for 12 items, the 12-item row). Never "no difference", "passed", "met", "beaten",
  "claim".
- Rules 20 and 21: every arm gets a number; a late or unanswered item counts F in both arms; abstain means escalate,
  budgeted score with the 5 percent budget, the on arm's excess abstentions drawn into the escalation batch by
  budgeted_score.py (seed 20261202, at most 30), the off arm's are attempt 4's. A gate result, if any, is stated in one
  line beside the number, never instead of it.

## 7. Limits, beside every figure

8 items, no figure per structure; items already read once by attempt 4; the arms share a pod, a commit and a config and differ in the switch alone (D-1577), with position_checks off in both,
so nothing is said of the coherent variant; attempt 4's figure beside is another run and description only; the step's text is not checked for truth; made-up items.

## 8. TO_FILL before the run (dated DECISIONS lines)

1. Seckin's yes to the spend (D-1442) and the cost cap from rp_model.py's live price.
2. The commit both arms run on and its digests; check 856 re-run on it; the dated line turning the switch on for the on arm's prompts file.
3. Role S's order record and staged prompts (digest, marked count equal to item count, largest prompt tokens).
4. Attempt 4's FINAL scorer pins against pilot prereg section 6.
5. The read time as a clock time with this addendum's SHA-256.
