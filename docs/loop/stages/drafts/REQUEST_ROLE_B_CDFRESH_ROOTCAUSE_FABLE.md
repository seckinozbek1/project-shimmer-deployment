# REQUEST_ROLE_B_CDFRESH_ROOTCAUSE_FABLE (DRAFT, not placed, not started)

Written 2026-12-03 by a lead helper for D-1272 track (2) (Seckin 01:32, G-20261203-0134): why the pipeline alone is
correct on only 4 of the 20 ContraDoc near-copy documents (0 of 16 positives), read from the saved outputs role B
already holds, with no new run. Context: D-1231 (N fixed 20), D-1246 (arm (d) not computable; quote-bearing bus
items dropped by the record reader), REQUEST_ROLE_B_CDFRESH_SCORE_N20 (the read whose inputs and work folder this
request reuses), CDFRESH_ARM_D_DIAGNOSIS_20261202.md. Format modelled on REQUEST_ROLE_B_CDFRESH_SCORE_N20.md; body equal to REQUEST_ROLE_B_CDFRESH_ROOTCAUSE_OPUS.md
except the reviewer, the folders and the independence paragraph.
Nothing here was read, launched, placed or started.

id: REQ-CDFRESH-ROOTCAUSE-FABLE-20261203
reviewer: Fable
written: WRITTEN
answer_by: ANSWER_BY
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_FABLE\ACK-REQ-CDFRESH-ROOTCAUSE-FABLE-20261203.md` (one line: "taken" and the time from your own clock) before step 1. Make the folder first with the folder command below.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per
Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command
(KMP_DUPLICATE_LIB_OK=TRUE is set by your start file). Give git the folder with `git -C <absolute path>` and give
every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>',
exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256`
(path in double quotes) or one `py -3.12 -c` call.

Reading files: read every file with your Read tool (and Grep or Glob to find things), never by naming it in a Bash
command line. Your settings refuse any Bash command line that names the full prompt files (the `prompts\` folder and
the B1 replay prompts), and you do not need those files here: the document text, the pipeline runs, B1's reply and
the gold are enough. If a Read is refused, do not work around it (no copy, no rename, no other tool, no script that
opens it): count it, note which kind of file it was (never its name if the name carries an id), and go on. If a single
command you need is refused, write the refused command and the refusal text to
`_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_FABLE\BLOCKED.md` (with any id in it replaced by `<id>`) and stop as in step 9.

Unpaid and read-only: no model call from any script, no API call, no rented machine, no network. You are role B.
Read ROLE_B_GATE.md first and keep its rules. Edit no input, delete nothing, move nothing, write nothing to any
repository, code store, worktree or ref (no `git worktree add`, no checkout, no fetch, no commit), and run no
pipeline, scorer, reader or light run. The only files you write are in your own notes folder NOTES (step 1) and the
hand-back folder OUT (step 8). This is your own reading, as a reviewer, of saved outputs; it scores nothing and
changes no recorded figure.

You are the second of two independent readers of the same outputs: an Opus role B session read them before you,
with the same request. Your reading must be independent of it: do not open, list or read its hand-back folder
`_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_OPUS\`, its notes folder `B\cdfresh_rootcause_opus\`, its session result
or error files, or any file whose name contains `ROOTCAUSE_OPUS`, and do not ask for its findings. Write your
hand-back so it stands on its own.

## What may leave role B (applies to OUT, BLOCKED.md, DONE.json and your final message)

Only: counts, pattern names (the fixed list of step 5), stage names (the fixed list of step 4), agent names as the
code spells them (for example VERIFIER, LEGAL_ANALYST), file, function and field names from the code, SHA-256 digests
of your own working files, and your fix proposals written in terms of code. Never: any document text, reply text
(pipeline or B1), quote or paraphrase of either, any item, document, source, bundle or run id, any per-document row
or per-document label, any gold value of a single document, anything from an answer key, or a description specific
enough to identify one document ("the document about ..."). A count cell may be any size; but write no sentence that
singles out one document. When in doubt, leave it out.

## Inputs (all already in your folders; none is copied for this request)

IN = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_score_n20\` (placed 2 Dec 23:21, MANIFEST.json
SHA-256 c4f4ffdd..., 3164 files). WORK = `<USER_HOME>\local\shimmer-roles\B\cdfresh_score_n20\` (your work folder
of REQ-CDFRESH-SCORE-N20-20261202). Both are read only.

| What | Where |
|---|---|
| The 20 B3 (pipeline) runs | the run folders your step 5 resolved, listed in `WORK\B3_RUNS_N20.json` (`{document id: run_dir}`); the entry folders `IN\session\batch\*_B3` they came from |
| The 20 B1 replies | your step 5 unpacked B1 passes (`<unpacked>\evidence\b1\groups`) of the `IN\session\batch\*_B1` entries |
| The document texts | `WORK\doc_text_n20\<document id>.md` (20 files) |
| The gold and tier | `WORK\GOLD_N20.json` (`{item id: {"gold", "tier"}}`) |
| Each arm's recorded outcome | `WORK\ROWS_N20_LOCAL.jsonl` (arms a_shimmer, b_b1, c_fallback, d_quote_fallback if present; `reason`, `shimmer_reason`, `b1_reason`) |
| Run metadata | `IN\runs\m1\...\light_run_summary.json`, `IN\runs\m2\...\light_run_summary.json`, each `seal_entry.json` |
| The pipeline code the runs ran | your code store's commit e9cccd287d64a628b7b1bc546bc901fdcb00941c (ref `refs/remotes/lead/beta-freeze-2`) |
| The labeller and scorer code | your scorer worktree SCORE_WT of REQ-CDFRESH-SCORE-N20 at 37ffeb70608496fbf4750423933e503e36f131d8 (`benchmark/adapters/common/records.py`, `benchmark/baselines/quote_read.py`, `benchmark/baselines/cd_fresh_classes.py`, `benchmark/baselines/newpools_read.py`) |

Code reading: if one of your existing worktrees has `git -C <worktree> rev-parse HEAD` equal to e9cccd28... and
`git -C <worktree> status --porcelain` empty, read the pipeline code there with Read and Grep. Otherwise read single
files with `git -C <your store> show e9cccd287d64a628b7b1bc546bc901fdcb00941c:<path>`. Make no new worktree.

## Steps

1. ACK as above. Then make NOTES = `<USER_HOME>\local\shimmer-roles\B\cdfresh_rootcause_fable\` (it must not
   exist before; if it does: write BLOCKED.md and stop) and OUT =
   `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_FABLE\` (it holds only your ACK file; if
   it holds a ROOTCAUSE.md or DONE.json already: stop and write nothing more). Record the start time from your clock.
2. Check the inputs exist: `WORK\B3_RUNS_N20.json` with 20 entries whose run folders exist, `WORK\GOLD_N20.json` with
   20 items (16 positive, 4 negative by your own earlier count), `WORK\doc_text_n20\` with 20 files,
   `WORK\ROWS_N20_LOCAL.jsonl` with 20 rows of arm a_shimmer, and the 20 unpacked B1 groups. Record each count and
   the SHA-256 of B3_RUNS_N20.json, GOLD_N20.json and ROWS_N20_LOCAL.jsonl. A missing or short input is not a stop:
   read what exists and count the rest as "not readable".
3. Which documents the pipeline got wrong. For each a_shimmer row, its outcome is
   `cd_fresh_classes.local_outcome(reason, shimmer_reason)` exactly as REQ-CDFRESH-SCORE-N20 step 11 used it (import
   it from SCORE_WT in one `py -3.12 -X utf8 -c` call that writes the outcomes to `NOTES\outcomes.json` and prints
   only the count per outcome and per gold class; never map a reason by hand). "Correct" is outcome C; every other
   outcome (W, A, F, or no row) is "not correct". Expected from the recorded read: 4 correct, 16 not correct. If your
   count differs, write both and go on with yours.
4. Learn the path a finding takes, from the code, before opening any run. Write in NOTES a short map of these stages
   with the file and function that does each (pipeline at e9cccd28, labeller at 37ffeb70). These are the stage names
   you use everywhere after this:
   - S1 reader: document to units (unit split, preamble u00, layers, anything recorded as lost or refused).
   - S2 assignment: which agents and which rules run on which unit (per-document assignment, declared rule scope,
     skip rules, `[scope: ...]` and `[requires: ...]`, `[compare: ...]`).
   - S3 agent generation: what each assigned agent returned for its unit and rule.
   - S4 envelope and parse: the agent's output read into items (envelope, core field aliases, forms dropped).
   - S5 pairing: passage or unit pairs chosen for a cross-unit comparison (passage pair step, pairs per unit).
   - S6 verifiability gate: uncited affirmative findings downgraded to UNCERTAIN.
   - S7 text screening: `text_screened` on contradiction, claim_not_met and rule_not_met items (INFRA-046).
   - S8 record reader: `records.py` `is_typed_record` and `read_bus` (a bus item is a record only with
     `record_verdict`, or as an UNCERTAIN refusal naming a rule).
   - S9 labeller and threshold: the document label made from the records (and any threshold or band it uses).
   - S10 other (named in a few words of code terms).
5. Read the documents, one at a time, every one of the 20 (the 4 correct ones too). For each, read: the document
   text; the B3 run's outputs (what each agent produced per unit and rule on the bus, `logs/agent_bus.jsonl` and the
   run's audit and summary files, which items became records under S8, the final label); B1's reply; and its gold.
   Decide where a contradiction the gold says is there was lost, or where a wrong one was kept. Write one private
   note per document in NOTES (these never leave NOTES). For every not-correct document choose exactly one primary
   pattern and zero or more secondary ones, from this fixed list:
   - P1 missed contradiction: no agent raised any item for the contradiction the gold names (the loss is at S3, or
     at S2 if no agent was asked).
   - P2 raised but dropped: an agent raised it, and a later step removed it or kept it from the label; name the step
     that dropped it: P2-S4 parse, P2-S6 verifiability gate, P2-S7 screening, P2-S8 record reader, P2-S9 threshold or
     labeller.
   - P3 wrong pair or wrong unit: an item was raised, but on the wrong pair of passages or the wrong unit, so it does
     not stand for the gold's contradiction (or the right pair was never put together at S5).
   - P4 scope or assignment: the agent able to find it was not run on the unit that holds it, or the rule was not
     applicable or not declared for it (S2).
   - P5 reader or format loss: the text that holds the contradiction was lost, split or garbled before any agent saw
     it (S1).
   - P6 false contradiction kept: on a negative, an item was raised and kept, and the label became positive.
   - P7 other: named in a few code words.
   For each of the 4 correct documents note only one of: "correct with records" or "correct with no record at all".
   Also note per document, privately: whether B1's reply was correct (from `b_b1` in ROWS_N20_LOCAL.jsonl through
   the same `local_outcome` call, never by hand), and which agents raised any item and how many items became
   records.
   Time: if at 75 minutes after your start time not all 20 are read, stop reading, count the unread ones as
   "not read in time", and go to step 6.
6. Count, in NOTES first (a small script of your own over your notes is fine; it prints counts only):
   - Table A: per pattern (P1 to P7, P2 split by stage), documents with it as primary and documents with it as
     secondary, each split by gold class (positive, negative). Rows add up to the not-correct count.
   - Table B: per stage S1 to S10, the number of documents whose primary loss happened there.
   - Table C (structure counts over all 20): documents where any agent raised a contradiction-type item; items raised
     in all, by agent name; items that became records under S8; records carrying a quote field; documents with no
     record at all; for the 16 not-correct: how many B1 got correct and how many B1 got wrong.
   - The correct documents: "correct with records" k, "correct with no record at all" k.
   - Unread or not readable: count and kind.
7. Fix proposals: at most 8, ranked by how many not-correct documents each would address (most first). Each one: a
   short title; the pattern(s) and the count of documents it addresses (primary, and secondary beside); the stage;
   the code location (file and function, saying which tree, e9cccd28 or 37ffeb70); what would change, in code terms;
   what it could break (false positives on negatives, other sets); and how it could be checked without a paid run (a
   fixture, a replay over saved outputs). Hard limits on proposals (Shimmer's rules): never weaken or remove the
   verifiability gate (S6) or the screening (S7); propose instead how findings could reach them in a form they accept;
   no keyword table or domain words in code (meaning goes to the model ensemble, regex keeps structure only); no
   model-taken amendments; no proposal that needs a sealed bundle changed without saying a re-seal follows. If fewer
   than 8 are justified by your counts, give fewer.
8. Hand back to OUT: `ROOTCAUSE.md`, in this order, with nothing from the forbidden list above:
   - reviewer (Fable), start and end time, documents read k of 20, not readable or not read in time, refused Reads
     (count and kind);
   - the SHA-256 of B3_RUNS_N20.json, GOLD_N20.json and ROWS_N20_LOCAL.jsonl as you read them, and your outcome
     count (C, W, A, F) beside the recorded 4 of 20;
   - your stage map of step 4 (stage name, file, function; no document content);
   - Tables A, B and C and the correct-document counts of step 6;
   - the ranked fix proposals of step 7;
   - at most 10 lines of plain findings in code terms (for example "items of agent X carry field Y but not Z, so S8
     drops them"), each tied to a count;
   - one line on how sure you are of the pattern calls, and which pattern pairs were hard to tell apart (counts only).
   Then `DONE.json` beside it, written last: `{"request": "REQ-CDFRESH-ROOTCAUSE-FABLE-20261203", "reviewer": "Fable",
   "status": "DONE" or "PARTIAL" or "STOPPED", "documents_read": N, "not_correct": N, "primary_by_pattern": {"P1": N,
   "P2-S4": N, "P2-S6": N, "P2-S7": N, "P2-S8": N, "P2-S9": N, "P3": N, "P4": N, "P5": N, "P6": N, "P7": N},
   "proposals": N, "rootcause_sha256": "<SHA-256 of ROOTCAUSE.md>"}`. Before writing DONE.json, read ROOTCAUSE.md
   back once and check it against the forbidden list; remove anything that fails.
9. STOP. Do nothing further. On a stop at any step: write `BLOCKED.md` in OUT (the step, the reason, any refusal
   text with ids replaced by `<id>`), then `DONE.json` with status "STOPPED" and `rootcause_sha256` null, and end.
   Never copy a note, a run file, a reply, a document, the gold or any id into `_xfer`.

---

## Notes for the lead (not part of what role B reads; cut at this heading when placing)

- What the lead places: only this request, notes cut, as
  `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_rootcause\REQUEST_ROLE_B_CDFRESH_ROOTCAUSE_FABLE.md`,
  with `written` from Get-Date in the placing command and `answer_by` = written plus 90 minutes. No input is copied:
  everything sits in `_xfer\lead_to_B\cdfresh_score_n20\` (MANIFEST c4f4ffdd) and role B's own
  `B\cdfresh_score_n20\` work folder. Write the placing into DECISIONS with the request's SHA-256; grep the placed copy
  for `=TRUE py` and any other env prefix (memory: role env prefix refused).
- Order (D-1272): the Opus session first; this Fable session only after the Opus DONE.json exists (the start file
  below guards on that file's presence only; it never reads it). The request forbids reading the Opus hand-back. At most two role sessions at once (LOOP-IO-A); the D-1272 track (1) re-score of arm (d) is a third
  role B session and must not overlap both.
- The Turkish FOR_SECKIN report with figures (D-1272) is the lead's, from the two hand-backs' counts.
- Start file `docs/loop/private/role_starts/start_b_cdfresh_rootcause_fable.cmd`, CRLF (memory: LF-only exits 255);
  add it to ALLOWED_STARTS.json; role_start_check PASS; then tools/loop/role_starter.py.

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_cdfresh_rootcause_fable_guard.txt"
rem Role B session CDFRESH_ROOTCAUSE_FABLE (D-1272 track 2): a Fable reviewer reads the 20 saved ContraDoc near-copy pipeline runs, B1 replies, documents and gold it already holds, document by document, and hands back error-pattern counts, loss stages and at most 8 ranked fix proposals in code terms; counts and code locations only, no text, quote, id or single-document label; unpaid, no model call from scripts, no network, nothing edited or deleted.
set CLAUDE_CODE_EFFORT_LEVEL=high
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\cdfresh_rootcause\REQUEST_ROLE_B_CDFRESH_ROOTCAUSE_FABLE.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_cdfresh_rootcause_fable_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\cdfresh_score_n20\MANIFEST.json (echo score_n20 inputs missing: stop & echo %DATE% %TIME% score_n20 MANIFEST missing>>"%~dp0b_cdfresh_rootcause_fable_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_OPUS\DONE.json (echo Opus root-cause session not finished: stop & echo %DATE% %TIME% CDFRESH_ROOTCAUSE_OPUS DONE missing>>"%~dp0b_cdfresh_rootcause_fable_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\CDFRESH_ROOTCAUSE_FABLE\DONE.json (echo CDFRESH_ROOTCAUSE_FABLE DONE exists already: stop & echo %DATE% %TIME% CDFRESH_ROOTCAUSE_FABLE DONE exists already>>"%~dp0b_cdfresh_rootcause_fable_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_cdfresh_rootcause_fable_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_rootcause\REQUEST_ROLE_B_CDFRESH_ROOTCAUSE_FABLE.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model fable --effort high --output-format json > "%~dp0session_result_B_CDFRESH_ROOTCAUSE_FABLE.json" 2> "%~dp0session_err_B_CDFRESH_ROOTCAUSE_FABLE.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_cdfresh_rootcause_fable_exit.txt"
```

### Points for the lead to check before placing

1. Tool list: D-1272's request shape asks for Read, Edit, Write and Bash only, so Grep and Glob are not in
   `--tools`; the request mentions them as optional. Either add "Grep,Glob" to `--tools` and `--allowedTools` (both
   read-only) or leave as is; role B then searches with Read alone, which is slower over 40 runs.
2. Time: 90 minutes is tight for 20 documents read in full at high effort; step 5 stops reading at 75 minutes and
   hands back "PARTIAL" with the unread count, so a late session still returns counts.
3. The request assumes role B still holds, unchanged, `B\cdfresh_score_n20\` (B3_RUNS_N20.json, GOLD_N20.json,
   doc_text_n20, ROWS_N20_LOCAL.jsonl), the unpacked B1 groups and SCORE_WT at 37ffeb70, and a store with
   e9cccd28 (ref `refs/remotes/lead/beta-freeze-2`, as REQ-AL1-B1J1-BUILD used). This helper could not look into role
   B's folder (the guard refuses it); step 2 counts what is missing instead of stopping.
4. The request calls `local_outcome` from SCORE_WT through one `py -3.12 -c` line; if role_start_check finds that
   form refused by role B's settings, ship a small pinned script instead (as run_causal_b1_stage.py in D-1271).
