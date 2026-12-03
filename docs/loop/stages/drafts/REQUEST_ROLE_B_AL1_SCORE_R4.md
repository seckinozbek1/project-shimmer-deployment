# REQUEST_ROLE_B_AL1_SCORE revision 4 (D-1217, D-1222; revises REQUEST_ROLE_B_AL1_SCORE.md revision 3)

id: REQ-AL1-SCORE-20261202-R4
written: 2026-12-02 18:45 +0300 (lead helper, draft; placed only after the B1-only J1 pass of AL1_B1J1_LAUNCH_STEPS_20261202.md has ended or passed its read time, every TO_FILL filled)
answer_by: TO_FILL (the placing time from Get-Date plus 90 minutes; the first line of ACK within 5 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\AL1_SCORE\ACK-REQ-AL1-SCORE-20261202-R4.md` (one line: "taken" and the time from your own clock) before step 1.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. Every Python script that may import torch runs through the wrapper: `py -3.12 -X utf8 <IN>\kmp_run.py <script> <args>`. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\AL1_SCORE\BLOCKED_R4.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Do not print any statement text, gold, key or reply. Your answer carries counts, figures and digests only.

Why revision 4. Your revision 3 take stopped at step 3 (BLOCKED_R3.md): the reader's b1_arm refused the staged B1 passes. They were not the declared B1 arm: the staging built the B1 prompts under doc_judge's G1 config (groups phi and qwen_tuned, Phi-3.5-mini and the tuned Qwen), not the NEWPOOLS J1 form the pre-registration declares (judge_direct and judge_reason on phi-4, form b1 only). Relabelling would score another model, so it is not done (D-1217 diagnosis (b)). Under D-1222 the B1 arm was run again, B1 alone, in the J1 form at e9cccd28 on all 47 tables (your REQ-AL1-B1J1-BUILD-20261202 prompts; two machines). This revision reads round 1 once, with two lines:

| Line | What it is | B1 | The 41 statements of the 10 tables whose B3 runs ended semantic_incomplete |
|---|---|---|---|
| R, the read-time line (of record) | the state at the read time 16:25:04 | declared B1 absent: every B1 item F; QS by the (d) rule with B1 absent | A in both B3 arms (pre-registration lines 255 to 260: a failed SEM-TAB B3 run reaches the reader as ABSTAIN, reason "abstain") |
| R-F | post-hoc sensitivity of R (D-1222 point 2), not the line of record | as R | F in both B3 arms and both QS arms |
| L, the later line (rule 13) | the new B1-only J1 pass composed with the same B3 runs; never replaces R | the new pass | A in B3, as R |
| L-F | post-hoc sensitivity of L | the new pass | F, as R-F |

The k line (D-1222 point 3): the 17:37:26 k = 1 line of your revision 3 read no reply and produced no figure. The read in step 5 below is the first and only scoring: it logs a second k = 1 line, and no look follows, whatever the result. The dry stage of step 4 reads invented keys only; its k lines are in its own folder and are not looks.

Labels on every figure (D-1222 point 5): every D (QS-after minus QS-before, and every pair) carries "Run not valid" and "the 37 valid tables of each B3 arm were selected by PROCESSOR refusals, not at random", with B3-after minus B3-before beside it; every D of line R also carries "declared B1 arm never ran at the read time"; every D of line L also carries "later line (rule 13), never replaces the read-time line"; R-F and L-F carry "post-hoc sensitivity (D-1222 point 2), not the line of record".

## Inputs (IN = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_score\inputs\`), by SHA-256 (any difference: STOP)

Every input of revision 3 stays as placed and is checked again with the same SHA-256 (kmp_run.py 74b2db86..., al1_paired.py d951d475..., al1_paired_checks.py f32db02d..., budgeted_score.py a668d50f..., budgeted_score_checks.py e3b53c31..., al1_rows.py b94e0a8e..., al1_rows_checks.py 20739a36..., al1_reader.bundle c7c0fd7d..., al1_reader_r2.bundle 6e1dd6a5..., al1_idmap.py 1d102e07..., al1_idmap_checks.py 6f6ce5d5..., RUNS_MANIFEST.json e625f610...; full values in revision 3's table). New in revision 4:

| File | SHA-256 |
|---|---|
| al1_r4.py (lead branch tools/, commit 696f5a4f: the F variant's ids, the abstain check, the read-time reads, the dry keys) | f5c0f1ccc570f6021cce8522bb348672cf358126bb30d3aa6f0fe6a4e37b00da |
| al1_r4_checks.py (same commit; 5 fixture checks with the pinned al1_rows.py) | c9390ec80617a622b0b71dfb9930e01512a2de38c1049c56154258e39f2bcff3 |
| RUNS_B1J1_MANIFEST.json (names, sizes, SHA-256 of the copied B1J1 run folders, written at placing) | TO_FILL |

`IN\runs_b1j1\` holds the B1-only J1 runs copied by the lead (of each run folder only `light_run_summary.json`, `plan.json` and `results\`): `m1\TO_FILL_RUN_ID` (24 tables, al1_001, 003, ..., 047) and `m2\TO_FILL_RUN_ID` (23 tables, al1_002, ..., 046), at e9cccd28, arm B1, component "AL1 route A B1-only J1 pass (D-1222)". Copy time TO_FILL.

Your own files: WORK = `<USER_HOME>\local\shimmer-roles\B\al1_work\` as in revision 3; SCORE_WT, the reader worktree of revision 3 at 1094c6f2f4237537f8b76e481295828cbc1fd3f3 (keep it; check HEAD and the eight file digests of revision 3 again); `<WORK>\al1_staged_r2\` (staged index ead4362d); `<WORK>\al1_staged_b1j1\` from REQ-AL1-B1J1-BUILD-20261202, its `staged_digests.json` SHA-256 TO_FILL (your hand-back's DONE.json), whose 47 `b1\replay_prompts.json` are the prompts of the new B1 passes; `<WORK>\al1_score_code\` of revision 3; and revision 3's `<WORK>\UNFINISHED.json` (e2c508d08857a4ea7858bd061e50f7b0a4e193eb8e83e1e0e9dabebea1bd7228), `IDMAP_AL1.json` (7f4cdcfe405987c11c7166b981c945e12b8aa16553e6929fa76aa22bdfe1fe84), `ARTICLE_MAP_AL1.json` (d2103dfd223fa9cd0eb0576ee0aef15643ce02875b39ef7c73f0a07b6c480f15), `ITEMS_AL1.json` (c4846700128a6f0448669ac003c3211b72e19fc986f20b485f9020c0c2ec8576) and `AL1_SET_IDS.json` (the SHA-256 your revision 3 hand-back reported). Revision 3's files are kept as they are; this revision writes only `_R4` names and the new names below.

## Steps

1. Checks. Every IN file as above, the run folders against RUNS_MANIFEST.json and RUNS_B1J1_MANIFEST.json, SCORE_WT (HEAD and the eight digests), your WORK files above by their SHA-256 (al1_staged_b1j1 by its staged_digests.json and every file it lists). Then run once each and report the last line: `budgeted_score_checks.py`, `al1_paired_checks.py`, `al1_rows_checks.py` (in `<WORK>\al1_score_code`; "all checks ran clean"), `<IN>\al1_idmap_checks.py --code <WORK>\al1_score_code` ("all 18 checks ran clean"), `<SCORE_WT>\benchmark\baselines\newpools_read_checks.py` ("all 106 checks ran clean"), and `py -3.12 -X utf8 <IN>\kmp_run.py <IN>\al1_r4_checks.py --code <WORK>\al1_score_code` ("all 5 checks ran clean"), each through kmp_run.py. A failed check: STOP, no read.
2. Word 1, from the run records only (no reply, no label), as revision 3 step 2 for the six system and after runs of `IN\runs\`, and for the two B1J1 runs of `IN\runs_b1j1\`: per run arm (B1 at the read time: none ran, so "declared B1 arm never ran"; B1 later: the B1J1 runs; B3_before: the system runs; B3_after: the after runs) the count of the 47 tables that ended exit 0 with integrity passed; each B1J1 run's `plan.json` must show arms ["B1"], system mode "component" with the reason "AL1 route A B1-only J1 pass (D-1222)", commit e9cccd287d64a628b7b1bc546bc901fdcb00941c and `code.files["config/cell_selection.json"]` 51d3dc5bc21c1504faef973386274c5b99492489b49c773cbcf17c9bb32d70ba (a difference: write it, it goes beside D as a reason for "Run not valid"). Word 1 is "Run not valid" for both lines (B3_before and B3_after each 37 of 47, under 45). Write `<WORK>\UNFINISHED_LATER.json`: revision 3's UNFINISHED.json with its B1 list replaced by the item ids (mapped through IDMAP_AL1.json, "<article>:<id>") of every table with no B1 result in the B1J1 runs (no exit_code entry, or no run folder); report its counts and SHA-256 (0 expected).
3. The F variant's lists, once each:
   `py -3.12 -X utf8 <IN>\kmp_run.py <IN>\al1_r4.py failed --map <WORK>\IDMAP_AL1.json --staged <WORK>\al1_staged_r2 --base <WORK>\UNFINISHED.json --out <WORK>\UNFINISHED_F_AL1.json`
   and the same with `--base <WORK>\UNFINISHED_LATER.json --out <WORK>\UNFINISHED_LATER_F_AL1.json`. Each must print "failed tables 10, items 41". Report the lines and SHA-256.
   Plans, once: write `<WORK>\PLAN_AL1_BEFORE_R4.json` and `<WORK>\PLAN_AL1_AFTER_R4.json` in the form of revision 3's plans (reading al1_sem, set file AL1_SET_IDS.json, the same keys), with two differences: (i) the B3 runs are the runs of all 47 tables of each side, including the 10 tables that ended exit 2 (al1_002, 009, 010, 011, 013, 021, 030, 031, 035, 047); revision 3 left them out "as no run", which made their 41 statements F; D-1222 point 2 puts them in, as the pre-registration's lines 255 to 260 state; (ii) both plans name the B1 passes of the two B1J1 runs (`IN\runs_b1j1\...`) with the B1 prompts files of your `<WORK>\al1_staged_b1j1` bundles (the measurement's prompts_sha256 must equal them; the reader refuses otherwise), and nothing of the old system runs' B1. Report both plans' SHA-256.
4. Dry stage, before any real read (D-1222 point 4). DRY = `<WORK>\al1_r4_dry\` (must not exist). With invented keys only:
   a. `py -3.12 -X utf8 <IN>\kmp_run.py <IN>\al1_r4.py invent-keys --keys <every key file your two R4 plans name> --out-dir <DRY>\keys --seed 20261203` (prints counts only; expected 47 files, 216 items, 2 gold values).
   b. Write `<DRY>\PLAN_BEFORE.json` and `<DRY>\PLAN_AFTER.json`: copies of the two R4 plans with each key path replaced by its invented copy, nothing else changed.
   c. Through the same commands as steps 5 to 10 below, with every output under DRY and the dry plans: both captures (`--out <DRY>\BEFORE_REPORT.json`, `<DRY>\AFTER_REPORT.json`), both `al1_idmap.py apply`, both `al1_r4.py reasons --require abstain` (step 7), both `al1_r4.py readtime`, the four `al1_rows.py rows`, the four `al1_idmap.py clusters --expect 23`, the four `budgeted_score.py score` and the four `al1_paired.py`.
   d. Report for the dry stage only exit codes, row counts, the reasons lines of step 7, the clusters lines and file SHA-256: never a figure (they score invented keys). Any non-zero exit, refusal or a reasons line that is not "abstain 41" with "absent from the read 0": STOP, write BLOCKED_R4.md with the line, no real read.
5. The one read (real keys), once per side, through the one composition path, with SHIMMER_MAIN_CHECKOUT unset:
   `py -3.12 -X utf8 <IN>\kmp_run.py <WORK>\al1_score_code\al1_rows.py capture --score-wt <SCORE_WT> --side before --reads-out <WORK>\READS_AL1_BEFORE_R4.jsonl -- --newpools --article-map <WORK>\ARTICLE_MAP_AL1.json read --plan <WORK>\PLAN_AL1_BEFORE_R4.json --k 1 --out <WORK>\AL1_BEFORE_REPORT_R4.json`
   and the same with `--side after`, `READS_AL1_AFTER_R4.jsonl`, `PLAN_AL1_AFTER_R4.json` and `AL1_AFTER_REPORT_R4.json`. Record printed lines (counts and figures only), the k = 1 lines and exit codes. A reader exit 2 or 4, or al1_rows exit 3: record it, do not run again; that read's arms are given to step 9 as refused (leave out its `--reads-*` flag), every one of their items counts F, and the hand-back writes the refusal where the figure would stand (rule 20).
6. Ids, once per read that exited 0: `al1_idmap.py apply --map <WORK>\IDMAP_AL1.json --reads-in <WORK>\READS_AL1_<SIDE>_R4.jsonl --reads-out <WORK>\READS_AL1_<SIDE>_R4_MAPPED.jsonl` (through kmp_run.py). Record the lines.
7. The failed runs' reasons, once per side: `al1_r4.py reasons --reads <WORK>\READS_AL1_<SIDE>_R4_MAPPED.jsonl --ids <WORK>\UNFINISHED_F_AL1.json --arm B3_<side>` (no --require here: the read is done; report the line, which goes beside every B3 and QS figure).
8. Read-time reads, once per side: `al1_r4.py readtime --reads-in <WORK>\READS_AL1_<SIDE>_R4_MAPPED.jsonl --side <side> --reads-out <WORK>\READS_AL1_<SIDE>_READTIME.jsonl`. It copies the B3 rows, writes no B1 row (the declared B1 arm never ran at the read time) and composes QS by quote_read's (d) rule with B1 absent: Shimmer's label where it is readable, else ABSTAIN (counted F by al1_rows, B1's part being F). Record its line.
9. Rows, once each (al1_rows.py rows through kmp_run.py, `--items <WORK>\ITEMS_AL1.json`):
   - R: `--reads-before <WORK>\READS_AL1_BEFORE_READTIME.jsonl --reads-after <WORK>\READS_AL1_AFTER_READTIME.jsonl --unfinished <WORK>\UNFINISHED.json --out <WORK>\ROWS_AL1_R.jsonl`
   - R-F: the same reads, `--unfinished <WORK>\UNFINISHED_F_AL1.json --out <WORK>\ROWS_AL1_RF.jsonl`
   - L: `--reads-before <WORK>\READS_AL1_BEFORE_R4_MAPPED.jsonl --reads-after <WORK>\READS_AL1_AFTER_R4_MAPPED.jsonl --unfinished <WORK>\UNFINISHED_LATER.json --out <WORK>\ROWS_AL1_L.jsonl`
   - L-F: the same reads, `--unfinished <WORK>\UNFINISHED_LATER_F_AL1.json --out <WORK>\ROWS_AL1_LF.jsonl`
   Record every printed line (per arm N, C, W, A, F, F-to-A, no result, QS overrides) and each rows file's SHA-256. Line R must show B1 "no result at the read time 216".
10. Clusters, once per rows file: `al1_idmap.py clusters --rows <rows file> --expect 23`. Exit 2: STOP, BLOCKED_R4.md, no score for any line.
11. Figures, once per rows file X in R, RF, L, LF:
    `budgeted_score.py score --rows <WORK>\ROWS_AL1_X.jsonl --seed 20261202 --batch-out <WORK>\AL1_X.human_batch.jsonl --key-out <WORK>\AL1_X.human_key.private.json --out <WORK>\AL1_X_REPORT.json`
    and `al1_paired.py --rows <WORK>\ROWS_AL1_X.jsonl --out <WORK>\AL1_X_PAIRED.json` (both through kmp_run.py from `<WORK>\al1_score_code`). Record every printed line and exit code. The headline word belongs to D at BA 0.05 only; the side measures carry no word.
12. Beside the figures, per line: revision 3 step 7's items (the share of composed labels taken from B1 with the kept and taken counts, from the step 5 reports, for line L only; the share of Unclear or unsettled B3 verdicts; the count labelled "A from the reader reason abstain (a run failure on SEM-TAB counts A under the pinned scorer)", from that line's reads); the step 7 reasons lines; the machine ids per run (step 2, B1J1 runs included); and the labels of D-1222 point 5 written above, word for word.
13. Escalation batch (rule 21 addendum, D-1161), from line R only (the line of record): copy `<WORK>\AL1_R.human_batch.jsonl` to `_xfer\B_to_lead_dev\ESCALATION\BATCH_AL1.jsonl` with the tables it names, blind as BATCH_NP was (no arm, gold, reason or score); if that file exists already, STOP this step and report. Report rows and SHA-256 of all four batches; only R's is copied.
14. Hand-back to `_xfer\B_to_lead_dev\AL1_SCORE\`: `AL1_SCORE_RESULT_R4.md` and `DONE_R4.json` (leave every earlier take's files as they are) with every digest and check line, the dry stage's exit codes and digests, the k lines, the word-1 result beside D, per line and arm the table (N, C, W, A, F, BA at 0, 5 and 10 percent, coverage, selective accuracy, escalation rate, strict accuracy, effective reliability, F rate), F-to-A counts, the al1_paired lines, step 12's items and the labels. Order the lines R, R-F, L, L-F, each under its own heading with its label. Copy the four AL1_X_REPORT.json and AL1_X_PAIRED.json there (figures only). Never copy reads, rows, the id map, the items list, the article map, gold, keys, the invented keys or the key files.
15. STOP. Do nothing further.

---

## Notes for the lead (not part of what role B reads; cut at this heading when placing)

- Place only after both B1J1 machines have ended or the read time T0 + 160 has passed (AL1_B1J1_LAUNCH_STEPS section 5), the run folders copied write-only into `IN\runs_b1j1\<m1|m2>\<run id>\` (light_run_summary.json, plan.json, results\ only) with RUNS_B1J1_MANIFEST.json, and role B's B1J1 hand-back checked (`al1_b1j1_launch_plan.py staged` PASS). Fill every TO_FILL (manifest SHA-256, run ids, copy time, the al1_staged_b1j1 staged_digests SHA-256, answer_by from Get-Date). Grep the placed copy for `=TRUE py` and any other env prefix.
- Inputs to place beside revision 3's (write-only, SHA-256 MATCH after copy): `tools/al1_r4.py` and `tools/al1_r4_checks.py` from commit 696f5a4f.
- If D-1222 condition 1 ends in a final "no fit" (no B1J1 run), this request is not placed; a separate short request reads the B3 arms alone with "declared B1 arm never ran; Run not valid", no all-F B1 line and no QS figure (D-1222 point 1).
- Start file `docs/loop/private/role_starts/start_b_al1_score_r4.cmd`, CRLF, 24 lines, none joined (checked from this block: 24 CRLF, no lone LF, each line its own command word; SHA-256 of that CRLF copy bbc4f895b56e92ec870873f8b7cadf65fec774354a9b8f65b45098620b214a83), text below (modelled on start_b_al1_score_r3.cmd; guards on DONE_R4.json and the new inputs); role_start_check PASS (the request's commands against role B's settings: the al1_r4.py lines must be ALLOWED), then role_starter.

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_al1_score_r4_guard.txt"
rem Role B session AL1_SCORE revision 4 (D-1217, D-1222: the B1-only J1 pass at e9cccd28 composed with the same B3 runs; the 10 failed tables' 41 statements in the plan as A, the F variant beside; dry stage on invented keys first; one read writing the read-time line with the declared B1 absent and the rule 13 later line); counts, figures and digests only; unpaid, no model call.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\al1_score\REQUEST_ROLE_B_AL1_SCORE_R4.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\RUNS_MANIFEST.json (echo runs manifest missing: stop & echo %DATE% %TIME% RUNS_MANIFEST missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\RUNS_B1J1_MANIFEST.json (echo B1J1 runs manifest missing: stop & echo %DATE% %TIME% RUNS_B1J1_MANIFEST missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\al1_reader_r2.bundle (echo reader bundle r2 missing: stop & echo %DATE% %TIME% reader bundle r2 missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\al1_rows.py (echo al1_rows.py missing: stop & echo %DATE% %TIME% al1_rows.py missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\al1_idmap.py (echo al1_idmap.py missing: stop & echo %DATE% %TIME% al1_idmap.py missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\al1_r4.py (echo al1_r4.py missing: stop & echo %DATE% %TIME% al1_r4.py missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_score\inputs\al1_r4_checks.py (echo al1_r4_checks.py missing: stop & echo %DATE% %TIME% al1_r4_checks.py missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\AL1_B1J1\DONE.json (echo AL1_B1J1 hand-back missing: stop & echo %DATE% %TIME% AL1_B1J1 DONE missing>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\AL1_SCORE\DONE_R4.json (echo AL1_SCORE DONE_R4 exists already: stop & echo %DATE% %TIME% AL1_SCORE DONE_R4 exists already>>"%~dp0b_al1_score_r4_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_al1_score_r4_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_score\REQUEST_ROLE_B_AL1_SCORE_R4.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_AL1_SCORE_R4.json" 2> "%~dp0session_err_B_AL1_SCORE_R4.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_al1_score_r4_exit.txt"
```
