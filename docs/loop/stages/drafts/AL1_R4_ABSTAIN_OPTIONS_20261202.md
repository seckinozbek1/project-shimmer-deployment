# AL1 R4: how the 41 statements of the 10 semantic_incomplete tables reach the reader (options for D-1239)

Written 2026-12-02 23:30 +0300 by a lead helper (read-only analysis and drafts; no launch, no role start, no commit).
Read: BLOCKED_R4.md and DONE_R4.json (role B, 23:06), DECISIONS D-1213, D-1217, D-1222 and the AL1 notes to 23:08,
ACTIVE_LEARNING_ROUND1_PREREG_20261202.md (FINAL), the D-1222 addendum draft, REQUEST_ROLE_B_AL1_SCORE_R4.md, the
reader code at 1094c6f2, al1_rows.py b94e0a8e (7812f06e), tools/al1_r4.py at 696f5a4f, and the lead's own unpaid
diagnosis (scratchpad al1_diag.md, D-1217 step 1). No reply, key, gold, label or role folder beyond the two hand-back
files was read.

## 1. Why the reader gives readable labels for the 41 items

Short answer: the labels come from the failed tables' own B3 runs, from the records those runs wrote before
PROCESSOR's refusal stopped the semantic work. They do not come from an earlier attempt or from B1. The adapter
(D-066, older than the prereg) treats a semantic_incomplete end as "not a run failure" and labels its items from
whatever records exist. The prereg's lead decision (lines 255 to 260) assumed that a failed SEM-TAB B3 run reaches the
reader as ABSTAIN. That holds for a run failure in the adapter's sense: a missing or invalid completion record, or a
failed, interrupted or stopped state with a non-zero pipeline exit. It does not hold for these 10 runs.

The chain, file:line at 1094c6f2 unless named otherwise:

1. What the 10 runs are. The diagnosis (D-1217 (a), al1_diag.md line 23) found each run's `audit/run_completion.json`
   with state "stopped", reached_end true, exit_code 0 and semantic_complete false. The pipeline itself exited 0.
   The "exit 2" in results/run_results.json is the controller's verdict: tools/ordinary_final_run.py:731-735 and 771-776
   assess `semantic_incomplete` as an integrity failure. scripts/run_completion.py:56-60 writes that state.
2. The plan names those run folders, so the reader reads them. fallback_read.prepare_set (fallback_read.py:278-283)
   takes the plan's b3_runs as {document: run folder} and calls beta_read.shimmer_arm (beta_read.py:301-329), which
   calls gate_score.system_arm (gate_score.py:313-328) and then system_test.system_rows (system_test.py:383-394). That
   function labels each document from its own run folder through score_corpus.benchmark_labels with
   scoring "detection_dev" (system_test.py:374).
3. tools/score_corpus.py:1336-1338 hands the run to the adapter's detection.label_pipeline_arm
   (benchmark/adapters/common/detection.py:425-463). That calls mapping.read_run (benchmark/adapters/common/mapping.py:454-481):
   - mapping.py:468-472: `completion = read_completion(run)`; when `semantically_incomplete_end(completion)` is true
     (mapping.py:313-320: state stopped, reached_end true, exit_code 0, semantic_complete false), the run is only
     marked `semantic_incomplete = True`. No failure reason is added.
   - mapping.py:481: `out["failure"] = bool(out["failure_reasons"])` stays False.
   - The module's own rule table says so: mapping.py:6-8, "D-066: a run that reached its end with exit code 0 and
     semantic_complete false is not a run failure; its items are labelled by lines 2 to 5".
4. detection._classify (detection.py:338-376) gives ABSTAIN with basis run_failure only `if run["failure"]`
   (detection.py:344-345). That is skipped here, so each item is labelled from the partial run's kept records and the
   cell step's decisions in the pairing map (detection.py:346-376; cell decisions read at 455-456). Where some exist,
   the label is FLAG or CLEAR. That is a readable label, which the dry stage counted "correct" or "wrong" against
   invented gold. Where none exist, or they conflict, the label is ABSTAIN with basis silence or conflict
   (detection.py:313-318, 367-376). This is the reader reason "abstain" (fallback_read.py:93-94), and it accounts
   for the 16 after-side abstains. It is not a run-failure abstain.
5. The labels cannot come from anywhere else:
   - The B3 rows come only from the plan's run folders, one per document (fallback_read.py:279-280; beta_read.py:288-291
     refuses two entries for one document).
   - B1 enters only the B1 arm and the QS composition (fallback_read.build_arms, fallback_read.py:106-135).
   - al1_rows.reads_from_call (al1_rows.py:289-306) writes B3_<side> from the system arm alone, and its reason is the
     reader's own: unreadable_reasons, else correct or wrong.
6. Why revision 3 gave F. With the 10 runs left out of the plan, shimmer_arm fills their items with label ABSTAIN
   and reason "missing" (beta_read.py:309-321, `"empty": {i: MISSING}`). outcome_from_reason makes "missing" F, and
   the F list makes it F through al1_rows.part_outcome (al1_rows.py:145-148). So no path in the pinned code turns
   these 41 into reason "abstain".

Side observation (no action): the two sides differ (before 41 of 41 readable, after 25 of 41) because the after runs
used a different cell_selection (de6e7cd0, prereg section 5 word 1). Their partial records differ.

## 2. Options

| | (a) force ABSTAIN for the F list in al1_r4.py | (b) leave the 10 tables out of the plans (revision 3 form) | (c) runs in the plans, reader as pinned (recommended) |
|---|---|---|---|
| What happens to the 41 | A new al1_r4 step rewrites the mapped reads before al1_rows: B3 rows of the 41 become label ABSTAIN with reason "abstain", and QS is recomposed by the (d) rule with B3 unreadable. Then R and L give A in B3, as D-1222 point 2 expected. (Doing it inside al1_rows.py is not possible without changing a prereg pin, b94e0a8e.) | Reason "missing", so F in B3 and F in QS through the F list. R becomes the same as R-F, and L the same as L-F: only two lines exist. | The 41 are labelled by the pinned adapter from their partial runs (D-066): before side readable 41 of 41, after side readable 25 and abstain 16 (the dry counts). R and L are read from the R4 plans as written. R-F and L-F stay beside as post-hoc sensitivity. |
| Prereg | Conflicts with rule 21 and section 4 ("never mapped by hand"; base outcome = outcome_from_reason of "the reader's own per-item reason"). Lines 255 to 260 chose to keep the scorer and reader unchanged and report the abstain count beside, rather than map anything by hand. (a) does the mapping those lines refused, and replaces 41 (before) and 25 (after) real labels. | Matches decision 13 only if a semantic_incomplete run is read as "no result at the read time". But these runs finished before the read time and the reader gives them results. Matches NEWPOOLS practice (13 of 81 left out). | Matches rule 21 and section 4 exactly: pinned reader, pinned adapter, the reader's own reasons, nothing mapped. Lines 255 to 260 were written so that whatever the pinned reader gives a failed run is taken unchanged, with its abstain count beside. Their factual premise ("reaches the reader as ABSTAIN") is false for D-066 runs, and the record says so. |
| D-1222 | Fulfils point 2's wording (A), against its own basis (the prereg lines it cites forbid hand mapping). | Reverses point 2 (its plan decision: "leaving them out was a deviation"). | Keeps point 2's plan decision (the runs go into the plan) and the F variant beside. Corrects only its expectation that they would count A. |
| Pins that change | al1_r4.py (f5c0f1cc) and al1_r4_checks.py (c9390ec8): new subcommand, new fixture check, guard neutralised, re-placed inputs; the addendum's A3 pin. al1_rows, budgeted_score, al1_paired and the reader stay. | None. Role B rewrites both plans (B3 runs 37, B1J1 B1 as now) and repeats the dry captures. | None. The R4 plans stand (7c09894c, d818558c), as do every IN file, SCORE_WT 1094c6f2 and the dry captures already made. Only the request's step 4d criterion and step 7 wording change. |
| Validity risk | Highest. A hand mapping chosen after the dry stage showed that the reader does otherwise. It discards the system's actual partial output, and on the before side it turns 41 readable labels into abstains. | Medium. It puts the conservative F as the line of record, against D-1222's plan decision, and makes R-F a duplicate, not a sensitivity line. | Low to medium. The 41 labels come from runs whose semantic work did not finish ("Run not valid" already stands beside every D). The decision is made after the dry stage showed the abstain counts on the real labels (0 of 41 and 16 of 41; no accuracy seen, gold invented). That fact must be written in D-1239. The R-F line shows how much the 41 move D. |
| Time | About 60 to 90 min before role B restarts (code, checks with neutralise and restore, commit, place, start file), then role B's run. | About 15 to 25 min of role B for the plans and the dry captures, then the run. | Role B restarts at once and continues from step 4c (about 40 to 60 min, unpaid). |

(c) variants considered and not taken:
- Print a forced-A line as a third sensitivity line. This needs (a)'s code, and it is a line no rule asks for.
- Re-run the 10 tables with `last_ask_refusal: "withheld"`. That is paid, a different system, and D-1222 excludes it.

## 3. Recommendation

(c). The prereg's governing rule is that the pinned reader's own reason decides each outcome, with nothing mapped by
hand. Lines 255 to 260 applied that rule: they predicted the reader would give "abstain", and the prediction was wrong
for semantic_incomplete runs because of D-066. D-1222 point 2's real decision was that the runs go into the plan, and
(c) keeps it. It needs no code, no pin and no new placement, and role B continues in the same session folder. The F
variant (R-F, L-F) shows what the 41 do to D. Every R and L figure carries one extra label naming the 41 as labelled
from partial runs. D-1239 states plainly that the choice was made after the dry stage's reason counts.

## 4. Drafts

### 4a. Answer file for role B

Place as `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_score\LEAD_ANSWER_AL1_R4_1.md` (exclusive create).
Before the restart, rename role B's `_xfer\B_to_lead_dev\AL1_SCORE\DONE_R4.json` to `DONE_R4_blocked_4d.json`. The R4
start file's guard refuses while DONE_R4.json exists, and the step 14 hand-back writes that name again. Leave
BLOCKED_R4.md as it is.

```
# LEAD_ANSWER_AL1_R4_1 (REQ-AL1-SCORE-20261202-R4, answer to BLOCKED_R4.md of 23:06; D-1239)

written: <Get-Date> +0300 by the lead
This answer overrides REQUEST_ROLE_B_AL1_SCORE_R4.md where they differ. Everything else in the request stands.

Your stop was right. The pinned adapter treats a run that ended semantic_incomplete as "not a run failure"
(D-066, benchmark/adapters/common/mapping.py:6-8 and 468-472). It labels those items from the partial run, so they
do not reach the reader as "abstain". Decided (D-1239): the reader and adapter stay as pinned, and nothing is mapped
by hand (rule 21). The 41 items count as the pinned reader labels them.

1. Keep everything you made: the R4 plans PLAN_AL1_BEFORE_R4.json (7c09894c...) and PLAN_AL1_AFTER_R4.json
   (d818558c...) with all 47 B3 runs per side, UNFINISHED_LATER.json, both F lists (fbddd3af...), and the dry folder
   <WORK>\al1_r4_dry\ with its keys, dry plans, captures and id-mapped reads (digests as in BLOCKED_R4.md). Do not
   redo them, and do not make a new dry folder.
2. Step 4c/4d, changed: run `al1_r4.py reasons` on both mapped dry reads WITHOUT `--require` (the same --ids
   UNFINISHED_F_AL1.json and --arm B3_<side>). Record both lines. The only stop condition for them is "absent from the
   read" other than 0. Then run the rest of step 4c in the same dry folder (both readtime, the four rows, the four
   clusters --expect 23, the four score, the four al1_paired). Any non-zero exit or refusal of those: STOP,
   BLOCKED_R4_2.md, no real read.
3. Step 7, unchanged as a command (no --require). The line goes beside every B3 and QS figure, as written.
4. The lines, renamed (step 9 commands unchanged):
   - R (of record): the 41 statements as the pinned reader labels them from their partial runs. Not "A in both
     B3 arms".
   - L: the same for the 41.
   - R-F and L-F: unchanged (F list), post-hoc sensitivity.
5. One more label, word for word, beside every D of lines R and L: "the 41 statements of the 10 tables whose B3 runs
   ended semantic_incomplete are labelled by the pinned adapter from those partial runs (D-066: not a run failure to
   the adapter); R-F beside shows them F (D-1239)". All the labels of the request stay.
6. Then steps 5 to 15 as written. Hand-back names as written (AL1_SCORE_RESULT_R4.md, DONE_R4.json). Your earlier
   DONE_R4.json was renamed DONE_R4_blocked_4d.json by the lead.
```

Start file (copy of start_b_al1_score_r4.cmd, CRLF, then role_start_check before role_starter). Name it
`start_b_al1_score_r4b.cmd` and change it in three places:
- one guard line `if not exist ..\_xfer\lead_to_B\al1_score\LEAD_ANSWER_AL1_R4_1.md (... exit /b 2)`;
- the guard and exit file names `b_al1_score_r4b_guard.txt` and `b_al1_score_r4b_exit.txt`, and the session files
  `session_result_B_AL1_SCORE_R4B.json` and `session_err_B_AL1_SCORE_R4B.txt`;
- the prompt: "Read ROLE_B_GATE.md in this folder: your role rules. Then read
  <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_score\REQUEST_ROLE_B_AL1_SCORE_R4.md and
  LEAD_ANSWER_AL1_R4_1.md beside it (the answer overrides the request where they differ), and continue from step 4c
  as the answer says, up to the request's STOP."

One role B session at a time: the causal facts step (start_b_causal_r2_seal4.cmd) runs now, so this start waits
until it ends.

### 4b. DECISIONS line

```
- 2026-12-02 HH:MM +0300 D-1239 (AL1 R4, role B's dry-stage stop BLOCKED_R4 23:06; decided by the lead under Part III, no question): the 41 statements of the 10 tables whose B3 runs ended semantic_incomplete count as the pinned reader labels them; nothing is mapped by hand. Cause: those runs' completion records read state stopped, reached_end true, exit 0, semantic_complete false (D-1217 (a)); the pinned adapter treats that as not a run failure (D-066, benchmark/adapters/common/mapping.py:6-8, 313-320, 468-481) and labels the items from the partial run's kept records and cell decisions (detection.py:338-376; run_failure ABSTAIN only at 344-345); the per-table exit 2 is the controller's integrity verdict (tools/ordinary_final_run.py:771-776). The prereg's lead decision (lines 255 to 260) kept the reader and scorer unchanged and refused any hand mapping; its premise that a failed SEM-TAB B3 run reaches the reader as "abstain" holds for an adapter run failure, not for a D-066 run. D-1222 point 2 stands on the plan (all 47 runs in, plans 7c09894c and d818558c unchanged) and is corrected on the outcome (not forced A). Not taken: (a) an al1_r4 step forcing ABSTAIN on the F list (hand mapping against rule 21 and section 4, new al1_r4 pin, would replace 41 and 25 real labels); (b) the 10 tables left out of the plans (reverses D-1222 point 2; R and L would equal R-F and L-F). Disclosed: chosen after the dry stage showed the reader's reasons on the 41 (before readable 41, abstain 0; after readable 25, abstain 16; gold invented, no accuracy seen). R-F and L-F stay beside as post-hoc sensitivity. Every R and L D gains the label "the 41 statements of the 10 tables whose B3 runs ended semantic_incomplete are labelled by the pinned adapter from those partial runs (D-066: not a run failure to the adapter); R-F beside shows them F (D-1239)". No pin changes (reader 1094c6f2, al1_rows b94e0a8e, al1_r4 f5c0f1cc, budgeted_score a668d50f, al1_paired d951d475). Answer LEAD_ANSWER_AL1_R4_1.md (<sha>) placed in _xfer\lead_to_B\al1_score; DONE_R4.json renamed DONE_R4_blocked_4d.json; role B continues from step 4c in the same dry folder (reasons without --require, stop only on absent other than 0) via start_b_al1_score_r4b.cmd (<sha>, role_start_check PASS) after the causal facts step ends. The addendum's A3 gains the matching dated note before step 5. Options: docs/loop/stages/drafts/AL1_R4_ABSTAIN_OPTIONS_20261202.md.
```

### 4c. Addendum note (ACTIVE_LEARNING_ROUND1_PREREG_ADDENDUM_20261202_D1222.md, appended under A3 before step 5)

```
- Dated note (D-1239, 2 Dec 23:xx): the dry stage (BLOCKED_R4) showed that the 10 semantic_incomplete runs do not
  reach the reader as "abstain": the pinned adapter treats a run that reached its end with exit 0 and
  semantic_complete false as not a run failure (D-066) and labels its items from the partial run. So in lines R and L
  the 41 statements count as the pinned reader labels them (before: 41 readable; after: 25 readable, 16 abstain, by
  the dry reasons lines), not A as the table above expected. The reader, adapter and scorers are unchanged and
  nothing is mapped by hand (rule 21, section 4). R-F and L-F (the 41 as F) stay beside as post-hoc sensitivity. This
  was decided after those reason counts were seen; no gold or accuracy was seen.
```
