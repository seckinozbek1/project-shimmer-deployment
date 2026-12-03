# Active-learning round 1: plan (DRAFT, 2 Dec 2026)

Written 2026-12-02 by a lead helper for G-20261202-1236 (Seckin 12:25, through the supervisor), under rule 21 and its
addendum (D-1149: this round's escalation batch is labelled by an AI panel, then feeds an active-learning round),
D-1150 and D-1152 (the quote-checked system is Shimmer). It is a plan, not a pre-registration: no set, figure or bar
here binds until the pre-registration is committed. Negotiation attempt 4 keeps priority over everything here.

The question: does the quote-checked system get better on table items no arm has seen, once the 22 panel-labelled
items and what they teach are in its example pool? Three arms on the same new items: B1 (the bare model), quote-checked
Shimmer before (QS-before) and quote-checked Shimmer after (QS-after). Scoring is by rule 21 (budgeted_score.py
a668d50f). The model-plus-panel figure of the 22 items stays escalation accounting only, labelled "AI panel, post hoc".

## 1. Where the example pool goes

### What exists today

- The table judge has no few-shot pool. In the quote-checked system the table verdict of the pipeline part (B3) comes
  from the JUDGE agent's `cell_claim` task (config/agent_contracts.json:135, declared by `[compare: cells]`, CELLS-A,
  CHOICE-A). It is one forward pass over a fixed answer set, decided from next-token probabilities against a measured
  threshold (`threshold_family: cell_claim`).
- Its whole prompt is one template in config/cell_selection.json:22 to 30 ("A table's caption and the cells selected for
  a claim follow ... Yes / No / Unclear"). Python fills it, and nothing else is sent.
- "Unclear" is already an answer, mapped to UNDECIDED. An unsettled or Unclear B3 answer falls to B1's label under the
  (d) rule (quote_read.build_quote_arm), which is why QS abstained only 16 times on np_sem and 6 times on np_st.
- The B1 part is the bare model with the NEWPOOLS replay prompt (staged `b1/replay_prompts.json`, passes_b1.json). It
  has no example slot and no "not sure" answer.
- Ruled out as a place for the examples:
  - agent_wrapper's "worked example" (scripts/agent_wrapper.py:1671, 1838) is built from each agent's own required
    fields, not task examples.
  - config/table_tools.json `examples` are tool-request forms.
  - The staged `workload/conventions/rules.md` holds the claims to judge: an example placed there would itself be judged.
  - The staged `workload/context/` folder is read as the document under review.

### Proposal

- **The pool goes into the cell_claim template only.** It is a fixed block of worked examples, written into
  config/cell_selection.json `decision.template` as literal text before CELLS. No new placeholder means no code change.
  Each example is the same form as a live call (caption, Python-selected cells, claim) followed by the panel's answer
  word:
  - supports gives Yes;
  - refutes gives No;
  - not sure gives Unclear.
- **All 22 items, with the 10 "not sure" ones kept.** They teach the Unclear answer, the system's own abstention, rather
  than the panel's labels as facts.
- **Cells for each example** are chosen by cell_selection.py, the live path, run on the example table with no model.
  Where selection returns nothing, the whole caption and table go in, cut to the template's cell limit, and that choice
  is recorded per example.
- **Size.** About 22 x 300 to 600 characters, or 2,000 to 3,500 tokens of prefill per judge call. The prefill time is
  measured in the smoke. If the cut-off below is crossed, a fixed subset is used instead: all 10 Unclear examples plus
  6 Yes and 6 No, or every one if fewer exist. Both the cut-off and the subset rule are written before any test reply.
- **The lessons** in the panel's notes (q005, q012, q015, q017, q018) become at most three plain instruction lines above
  the examples. For example: "If the claim names a figure, term or test the table does not show, answer Unclear." The
  lines are written from the notes alone, before any test reply exists, and listed verbatim in the pre-registration.
  They are a second change on top of the examples, so the pre-registration names them as part of "after"; they are not
  a separate arm, since money allows no fourth arm.
- **B1 stays as it is.** It is the bare-model arm, and QS-after is built from B3-after with the same B1 run as
  QS-before. So only the pipeline part learns, and B1 runs once.

### No leakage

- The examples come from np_sem and np_st items (NEWPOOLS big sets). The test items come from units the NEWPOOLS draw
  excluded or never drew, so articles and papers are disjoint by whole-unit construction (section 2). Python checks it
  before staging: no example table id or article id appears in the test set.
- The gold label is never used:
  - Every example answer is the panel's majority word (docs/loop/private/ESCALATION_ANSWERS.md).
  - The batch's gold-key file stays with role B.
  - The 22 items' own figures (model plus panel) are not test figures.
- Provenance is stated in the pre-registration. The answers come from cloud models (2 Fable + 1 Opus), so "after" is
  partly taught by a cloud panel. It is reported as "examples labelled by an AI panel, not human".

### Threshold

The cell_claim threshold was measured without examples. Adding examples moves the probabilities. The plan keeps the
measured threshold unchanged, pre-registered, and reports the share of unsettled and Unclear answers before and after
beside every figure. Re-measuring the threshold needs a development set and is out of this round's money.

### Re-seal (CONTROLLER-BINDING)

- **Light path: none.** The arm runs at a commit derived from e9cccd28 plus the one config change, with the same pin
  (pin_bcv_e9cccd28.json) and install lock. This is the pattern adapter step 1 used (3f9b5c67 = e9cccd28 plus 5 files,
  same pin).
- **The sealed path is different.** config/cell_selection.json is part of the run's tree, so any sealed bundle built
  from it is new and sealed fresh. Making "after" the product default also needs the Phase B DELTA (INFRA-059) and its
  re-seal. Neither is part of this round.
- **light_run since Phase A (206c8891):**
  - QS-before is the system run, B3 and B1 together at e9cccd28, mode `system`.
  - B3-after alone at the derived commit is `--component "B3 part of QS-after; its B1 part is the QS-before B1 run"`.
  - Neither is a plain-Shimmer arm.

## 2. New items: what is left

From role B's NEWPOOLS_DRAW result (sets.json 41ecec17, counts.json 511e3e85, 1 Dec), the adapter pre-registration
section 2, SET_INVENTORY_20261120.md and DECISIONS:

| Pool | Left that no arm has run on | Status |
|---|---|---|
| SciTab | 0 papers outside the closed sets. NEWPOOLS took the last 12 unused papers (118 claims). The sealed manifest's 688 remaining claims are the closed final test. The adapter's sft and grpo pools hold 38 and 50 SciTab rows. | Exhausted for an honest new-item reading, except the adapter's training rows. |
| ContraDoc | 0 (all 891 documents in earlier lists). | Exhausted; not a table task anyway. |
| SEM-TAB micro_3, micro_4 | micro_3: 2 articles, 29 statements (17 entailed, 12 refuted). micro_4: 4 articles, 25 statements (19, 6). About 11 tables. Drawn 1 Dec and never built or run (REQUEST_ROLE_B_NEWPOOLS_BUNDLES: "no SEM-TAB micro_3 or micro_4"). | Truly untouched by every arm. Whether the adapter's contamination.json kept them out of sft and grpo is a role B check (it lists "the NEWPOOLS sets"). |
| SEM-TAB manual train, rest | After NEWPOOLS, 366 of 421 articles were left. The adapter's data_v2 then took SEM-TAB rows from that pool: sft 2,400, grpo 1,318, eval 247 (eval became adapter step 1's 68 items, so it is used). | sft and grpo rows were never run by B1, B3 or QS. They trained the adapter (sft) or a second adapter (grpo), and the adapter is not an arm here. How many articles are outside sft, grpo and eval is a role B count; it is probably near zero. |
| np_sem, np_st, adapter step 1's 47 tables, SEM-TAB 15 to 21, beta sets | 0 | Already run by B1 and B3, and read. |

So:

- **Only micro_3 and micro_4 (54 statements, about 11 tables) are new in every sense.** That is too few for a reading
  (section 5).
- **The nearest honest top-up is the adapter's grpo SEM-TAB pool**, by seeded whole-article draw. The grpo rows (the
  second adapter's pool, "treated as trained on") are preferred over sft, which trained the candidate adapter that may
  later enter Shimmer. No arm in this round ever saw them, and the base model was not trained on them.
  - The cost of this choice: those articles can never be an unseen item for a reading that includes the second adapter.
    The candidate adapter's sft articles stay untouched.
  - License and split: SEM-TAB-FACTS manual train (the shared-task release used throughout); the two classes, entailed
    and refuted, as in NEWPOOLS.
  - Every figure carries the line: "new to every arm in this round; drawn from the adapter's training pool".
- **Rejected: np_sem or np_st tables outside the example tables.** Only B3-after would need to run, at about 170 s a
  table, but these items were run and their figures read, and the examples were chosen from their abstentions. That is
  a development reading with selection seen, and it is not what Seckin asked for.
- **SciTab:** no new unit outside the closed sets, so the test is SEM-TAB only. The 11 SciTab examples stay in the pool;
  they teach the answer form. If Seckin wants a SciTab line, the 50 grpo SciTab rows are the only source; this plan
  does not recommend them.

## 3. Cost

Measured inputs (DECISIONS and the adapter pre-registration section 6):

- B1: about 220 s a SEM-TAB item (88 runs at e9cccd28).
- B3 plain: 167 s a table (adapter smoke 158 s on 5 tables). B3-after is taken as 170 s, plus the extra prefill measured
  in the smoke.
- About 490 s machine setup, and about 500 s launch, activation and termination, so about 990 s of overhead billed per
  machine.
- A10 at 1.29 USD an hour. Guard factor 1.3 on the forecast.

All three arms are needed: the items are new, so no "before" run can be reused. That is B1 once plus B3-before plus
B3-after, about 557 s a table. QS-before and QS-after are composed in Python with no run.

| Budget (guard figure) | Expected | Machines | Tables | Statements (about 5 a table, as np_sem's 409 in 81) | Wall time |
|---|---|---|---|---|---|
| 15 USD | 11.5 USD | 6 (2 a run group) | 47 | about 235 | about 1 h 35 min |
| 15 USD | 11.5 USD | 3 | 52 | about 260 | about 3 h 10 min |
| 10 USD | 7.7 USD | 6 | 27 | about 135 | about 1 h |
| 10 USD | 7.7 USD | 3 | 33 | about 165 | about 2 h |
| micro_3 and micro_4 only | 3.3 USD (guard 4.2) | 3 | about 11 | 54 | about 45 min |

A one-table smoke of B3-after (examples in the prompt, prefill measured) comes first, at about 0.5 USD inside the
figures above.

The money is tight:

- The 15 USD exists only if attempt 4 ends near its 16.5 USD forecast. Its cap is about 24.8, and if it runs to the
  cap about 7 USD remain.
- The size is therefore fixed after attempt 4's machines have ended and the guard's remaining figure is read, from the
  table rows above (rule fixed before: the largest row whose guard figure fits the remaining money minus 2 USD).
- That choice is written before any test reply.

## 4. Earliest start

Attempt 4 keeps priority: its code is being built now, its run is about 15:00 to 16:30, and the helpers and money go to
it first.

| Step | What | Earliest |
|---|---|---|
| a | Pre-registration DRAFT: sets, arms, the template text with the 22 examples and lessons verbatim, threshold kept, rule 21 scoring, the size rule of section 3, read time. | 13:30 to 14:15 |
| b | Two blind Opus reviews. | 14:15 to 14:45 |
| c | Build, laptop, free: example cells by cell_selection.py on the 16 example tables; the derived commit (config change only); light_run checks. Role B request: the draw (micro_3 and micro_4 plus the seeded grpo top-up), the contamination check of micro_3 and micro_4, staging by stage_workload (no answer keys), digests. | 14:15 to 15:15 |
| d | No re-seal on the light path. | |
| e | Smoke: one table, B3-after, about 0.5 USD. | about 15:15 |
| f | Launch, sized by the section 3 rule once attempt 4's spend is booked. | about 16:30 to 16:45 |
| g | Read at T0 plus the wall time of the chosen row plus 15 minutes; late items on their own line (rule 13). | about 18:15 to 18:30 for the 6-machine 47-table row |

If Seckin accepts attempt 4's cap being reserved in full, the launch can move to about 15:15, right after attempt 4's
launch, with the 10 USD row.

## 5. Power, plainly

- After minus before is paired on the same statements, so it moves only on statements where the examples change B3's
  answer and the (d) rule keeps B3's answer. Expect such changed statements to be 5 to 10 percent; 8 percent is
  assumed.
- At about 235 statements (47 tables):
  - the 95 percent interval on after minus before is about plus or minus 4 to 5 points, after table clustering (factor
    about 1.3);
  - a real gain needs to be about 7 points before it would usually show (80 percent power);
  - a 2 or 3 point gain will most likely read "inconclusive".
- At about 135 statements (27 tables): plus or minus about 6 points, and only a gain near 9 points would usually show.
- At micro_3 and micro_4 alone (54 statements): plus or minus about 10 points, so it can only show a very large change.
  It is a smoke, not a reading.
- The pre-registration states the outcome words in advance: "better", "no clear change" and "worse", by the interval
  against 0, and "inconclusive" when the interval spans plus and minus 3 points.

## 6. Decisions for Seckin

1. **Test items.** Recommended: micro_3 and micro_4 plus a seeded whole-article draw from the adapter's grpo SEM-TAB
   pool. The pool is new to every arm in this round but was used to train the second adapter. The alternative,
   micro_3 and micro_4 only, is truly untouched but too small to read.
2. **Size and timing.** Recommended: size the round after attempt 4's spend is booked, by the section 3 rule, and launch
   about 16:30. The alternative is the 10 USD row, launched about 15:15, with attempt 4's cap reserved in full.
3. **The lesson lines.** Up to three instruction lines from the panel notes ride with the examples as one "after"
   change. If Seckin wants the examples' effect alone, the lessons wait for a later round.
