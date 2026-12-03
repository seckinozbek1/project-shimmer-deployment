# Causal prompts request to role B: re-placement steps (2 December 2026)

Prepared 22:20 to 22:35 +0300 by a lead helper under D-1166, D-1219 item 4 and D-1224, after the leakage job
`causal-leak2-20261202` ended done at 22:19 (DECISIONS line of 22:20). Nothing was placed, launched, committed,
pushed or deleted. No answer key, reply, item or role folder was read (the hook refused even a listing of
`_xfer\lead_to_B`; only `_handoff` and `_xfer` folder names were listed). Lead tip at the time: 4d7eb152.

Files prepared:

| File | SHA-256 | What |
|---|---|---|
| `docs/loop/stages/drafts/REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md` | `29a901c1d99abc564b5b55796c2767cf12a66ca9e50baceaf25ba6b241f58d1b` (19,724 bytes) | the full updated request, two phases; its "Notes for the lead" are cut at placement |
| scratchpad `causal_r2_B_INPUTS.json` | `c9d62cd6c87fd197b4e57c8314d2bc5fc62fdeef3db13021a15cee98b95e6451` | B_INPUTS.json as it will be placed |
| scratchpad `start_b_causal_r2_seal.cmd` | `df982e7e5ca6f9ccb1b636778187d5d2d6171f1a16cb169d6998dc86dd832b99` (2,569 bytes, CRLF) | phase 1 start file |
| scratchpad `start_b_causal_r2_finish.cmd` | `d43f36c9dd7e5f28b014aafad8bbcd80e9059f7a2bfc480b0699cae38d0b4c19` (2,870 bytes, CRLF) | phase 2 start file |
| scratchpad `make_causal_r2_starts.py` | (generator of the two start files; already run, wrote to the scratchpad only) | |
| scratchpad `place_causal_r2.py` | (pins the four values above) | the place script, not run |

Scratchpad = `<USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad`.
A dry call of `place_common.live_request` on the R2 draft passed (no placeholder, no environment prefix, one
written and one answer_by line, notes cut; 18,690 bytes live). The WANT values in place_causal_r2.py match
the B_INPUTS file.

## 1. What B_INPUTS.json holds, and where the digests are

The digests are NOT on the laptop and do not need to come back. By design (tools/loop/leakage_job.py docstring,
lines 15 and 16, D-1166) they stay on the persistent Lambda file system at
`/home/ubuntu/shimmer-filesystem/causal_leakage/causal-leak2-20261202/` (the job renamed the `.partial` folder to
its final name at the end: `os.replace(partial, store)`, and job_report.json `store` names that path). Role B never
receives them (the 13:06 draft's own rule, unchanged); the 30 November start file's line "the lead copies ... the
two leakage digests to _xfer\lead_to_B\causal_beta" is obsolete. B_INPUTS needs only their SHA-256, taken from
`external/s05/CAUSAL_LEAK2_20261202/results/shimmer-loop-suite-causal-leak2-20261202t182952/results/job_report.json`
(SHA-256 `39b1c8d6...0bda`; the partial run's report `7655204a...fadb`; manifest `aad1c080...7bf8`).

| Key | Value |
|---|---|
| `frozen_commit` | `c5c18f936e8bdec04f050bb3211b55574a324f8b` (lane/causal-beta, the 30 Nov registration commit) |
| `bundle` | `..\causal_beta\shimmer_causal_beta.bundle`, 12,660,460 bytes, `a01ed4a22db41d4e881647ae68b03d004afb26c533d5003e3522af2af14faa5c` (values from the 13:06 draft; the helper could not read the folder to re-hash it; role B checks both at step 0) |
| `max_context` | 32768: D-078 item 8 (main reading agent context 32768, allowance 2048); equal to `max_position_embeddings` in the pinned base's config.json at revision bdd40416 (read from the local cache), which is what `bare_model.max_context()` returns for the local arms |
| `output_allowance` | 2048 |
| `token_counter` | `benchmark/dryrun/token_counter.py`, blob `99918689...329a` (same at c5c18f93, 64a472a1 and the tip), SHA-256 LF `108040c9...6205` (the CRLF form is `95e8c968`, as D-S56 and the BUNT line record) |
| `leakage_digest_training_sha256` | `546092a1bb0bf39d804b9eb8ff6c816319f817fa2b415ba33fb1f82518544ef1` (188,967,905 bytes, 14 mix files, 64,439 rows, embedded on the A10 GPU, limit 1,024 tokens, part size 5,000) |
| `leakage_digest_findver_sha256` | `040bc4c39c7c2e61ffb43ec841c8c9cbd7a26e62dd1b8653ff1e612a7fae0ccc` (107,466,213 bytes, 255 files, 72,117 rows, not embedded) |
| `causal_b_check_sha256` | `0609249b6410c3f25ccf14b55365a65bc750fb272a22cfc7f769fac50f6528d2` (blob `a0106645`; byte-equal at 7070bb8c, 64a472a1 and 4d7eb152) |

Cheapest way to check the digests still exist before the check launch: none is needed. The reuse-mode launch
itself refuses (exit 3, before any embedding) unless `training_runs_leakage.json.gz` and
`findver_reports_leakage.json.gz` in that folder have exactly these SHA-256 values (leakage_job.py lines 339 to
344). The file system cannot be read without a running machine, so no unpaid check exists. If a separate look is
wanted anyway, the existing tool is `tools/loop/fs_listing.py` (names and sizes only, one guarded launch, default
cap 1 USD); it is not recommended, since it costs a launch and proves less than the reuse launch's own hash
check. If the digests ever must come to the laptop, no existing tool does that, and it would break the design
(they would then sit beside role B's material on one machine); do not.

## 2. Changes from the 13:06 draft (all in REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md)

1. Every TO_FILL and MISSING value filled (table above); B checks each B_INPUTS key against the request.
2. No re-binding of role B's code: every file role B runs (both adapters, `adapters/common/*`, `causal_probe.py`,
   `causal_probe_prompt.json`, `b1_prompt.json`, `bare_model.py`, `causal_engine.py`, the token counter,
   `config/final_models.json`, the registration, ROLE_B) has the same git blob at c5c18f93 and at 4d7eb152. The
   four plan section 9 rows re-pinned since (scripts/pipeline.py 6a75d2d4, causal_probe_cloud.py 7b3f0357,
   causal_probe_cloud_budget.json e0f72699, cloud_reference.py ae1a6178) are not run by role B; B's step 0
   compares the plan table at c5c18f93 with c5c18f93's files, which agree. So the existing bundle is reused and
   no new bundle is made. The re-binding that does matter is on the lead side: `causal_b_check_sha256` must
   equal the file at the commit the check launch is bound to (true for any commit from 7070bb8c to 4d7eb152).
3. Placed in a NEW folder `_xfer\lead_to_B\causal_beta_r2\` (the old 30 November request sits in
   `causal_beta\` under the same name, so an exclusive create there would fail; nothing is deleted). The R2
   request says the old one is replaced and must not be carried out; the bundle is referenced in `causal_beta\`.
4. Two phases with two start files (the draft's "new start of this request" made concrete): phase 1 ends at
   `_handoff\BCAUSAL_SEALED.json`; phase 2 starts only when `roleb_results.tar.gz` and `RESULTS_SHA256.txt`
   exist. Phase 1 writes `B\work\CAUSAL_PHASE1.json` so phase 2 re-checks the worktree and downloads.
5. Worktree `B\code_causal\` (a new name, so it does not collide with `B\code\` from earlier sessions).
6. Step 6 commands carry `--max-context 32768 --output-allowance 2048 --token-counter benchmark/dryrun/token_counter.py`;
   a CounterRefused is a STOP, never a fetch; cut counts reported (expected 0).
7. Answer-by from the clock at placement (phase 1: written plus 60 min); phase 2: 60 min after line 2 of
   RESULTS_SHA256.txt (the lead writes line 1 the archive SHA-256, line 2 the time).
8. CAUSAL_MANIFEST.json also records the B_INPUTS values and the results archive's SHA-256.
9. The precedence line adds: where ROLE_B section 4 or CAUSAL_PROBE_LEAKAGE.md section 4 say the check runs on
   the laptop, the request wins (D-1166).

## 3. Placement commands (lead, main checkout, in this order)

1. Commit the R2 draft and this note first (one add per call, staged diff scanned for key patterns), so the
   place script's pin `29a901c1...` is a committed draft. If the draft is edited, re-pin `DRAFT_SHA`.
2. Make sure fewer than two role sessions run: `py -3.12 -X utf8 tools/loop/role_starter.py status`.
3. Place (writes the request and B_INPUTS into the new folder and both start files into role_starts, exclusive
   create, hashes checked; prints written and answer_by):

       py -3.12 -I <USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad\place_causal_r2.py

   (`-I` keeps the scratchpad's place_common import working because the script adds its own folder to sys.path.)
4. Add `start_b_causal_r2_seal.cmd` and `start_b_causal_r2_finish.cmd` to `docs/loop/private/role_starts/ALLOWED_STARTS.json`
   as two SEPARATE list entries (see conflict 6 below).
5. Check both: `py -3.12 -X utf8 tools/loop/role_start_check.py docs/loop/private/role_starts/start_b_causal_r2_seal.cmd`
   and the same for the finish file. Expect PASS. The finish file's guards fail until phase 1 and the check launch
   are done, which is right: start it only then.
6. Start phase 1: `py -3.12 -X utf8 tools/loop/role_starter.py start start_b_causal_r2_seal.cmd`; add the printed
   FOR_SECKIN line; `tools/loop/promise_watch.py add` for BCAUSAL_SEALED by the answer_by time.
7. After `_handoff\BCAUSAL_SEALED.json` (read it: status, archive SHA-256 and size, member count): prepare the
   reuse-mode check launch (its own steps, not in this note): a copy of the leak2 runner snapshot
   (`docs/loop/private/runner_snapshots/20261202_causal_leak2`) with a new `job_spec.json` whose `job` is a NEW name
   (for example `causal-bcheck-20261202`), `roleb` true, `reuse` = `{"job": "causal-leak2-20261202", "a_sha256":
   "546092a1...", "b_sha256": "040bc4c3..."}`, the other keys as in leak2 (lead_inputs.tar.gz is still required and
   extracted in reuse mode); `roleb_seal.json` and `roleb_sealed.tar.gz` copied byte for byte, unopened, from
   `_xfer\B_to_seals\causal_leakage\` into the snapshot, hashes checked against BCAUSAL_SEALED.json; a new
   `suite_launch` manifest (leakage-digest kind, both role B files, results_dir under external/s05) bound to a
   commit on backup-private holding causal_b_check.py `0609249b...`; one A10, guard reading under 750 and at most 4
   machines (D-1232). D-1166's note forecast about 0.5 USD; the environment build alone took about 5 minutes in
   leak2.
8. When it ends exit 0: copy `roleb_results.tar.gz` unopened to `_xfer\lead_to_B\causal_leakage\` (new folder) and
   write `RESULTS_SHA256.txt` there (line 1 the SHA-256, line 2 the time from Get-Date). Then
   `role_starter.py start start_b_causal_r2_finish.cmd`, FOR_SECKIN line, promise_watch line.

### Start file text (CRLF; each line its own command)

`start_b_causal_r2_seal.cmd`:

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_causal_r2_seal_guard.txt"
rem Role B session CAUSAL_R2 phase 1 (D-1166, D-1219 item 4, D-1224): code store from the 30 Nov bundle (c5c18f93), downloads, checks, population counts, seal of the leakage inputs for the lead's rented check; counts and digests only; unpaid, no model call, no embedding.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\causal_beta_r2\REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\causal_beta_r2\B_INPUTS.json (echo B_INPUTS.json missing: stop & echo %DATE% %TIME% B_INPUTS.json missing>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\causal_beta\shimmer_causal_beta.bundle (echo git bundle missing: stop & echo %DATE% %TIME% git bundle missing>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_seals (echo B_to_seals missing: stop & echo %DATE% %TIME% B_to_seals missing>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
if exist ..\_handoff\BCAUSAL_SEALED.json (echo BCAUSAL_SEALED exists already: stop & echo %DATE% %TIME% BCAUSAL_SEALED exists already>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
if exist ..\_handoff\BCAUSAL_DONE.json (echo BCAUSAL_DONE exists already: stop & echo %DATE% %TIME% BCAUSAL_DONE exists already>>"%~dp0b_causal_r2_seal_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_causal_r2_seal_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\causal_beta_r2\REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md, phase 1 (steps 0 to 4a), up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_seals" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_CAUSAL_R2_SEAL.json" 2> "%~dp0session_err_B_CAUSAL_R2_SEAL.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_causal_r2_seal_exit.txt"
```

`start_b_causal_r2_finish.cmd`: the same frame, stem `b_causal_r2_finish`, the rem line for phase 2, these guards
(request present, `_handoff\BCAUSAL_SEALED.json` present, `_xfer\lead_to_B\causal_leakage\roleb_results.tar.gz`
present, `RESULTS_SHA256.txt` present, `_xfer\B_to_lead_dev` present, `_handoff\BCAUSAL_DONE.json` absent), the
prompt "... phase 2 (steps 4c to 10), up to its STOP." and add-dirs `_handoff`, `_xfer\B_to_lead_dev`,
`_xfer\lead_to_B`, `_xfer\B_to_R`, `_xfer\B_to_C`, `_xfer\B_to_V`, `_xfer\V_to_B`; output files
`session_result_B_CAUSAL_R2_FINISH.json` and `session_err_B_CAUSAL_R2_FINISH.txt`. The exact bytes are the
scratchpad file (pinned `d43f36c9...`).

## 4. What role B hands back, and how long

| When | File | Lead reads |
|---|---|---|
| phase 1 | `_handoff\BCAUSAL_SEALED.json` | status, time, archive SHA-256 and size, member count |
| phase 1 | `_xfer\B_to_seals\causal_leakage\roleb_sealed.tar.gz`, `roleb_seal.json` | hashes only; copied unopened to the check launch (the seal JSON holds member names and digests only, but the lead need not open it either) |
| phase 1 and 2 | `_handoff\B_SIZES_CAUSAL.json` | counts and digests only |
| phase 2 | `_handoff\BCAUSAL_DONE.json` | status word and time |
| phase 2 | `_xfer\B_to_R\causal_cloud_b1_subset.json`, `CAUSAL_CLOUD_SUBSET_MANIFEST.json` | the manifest's SHA-256 and prompt count only (role R's input) |
| phase 2 | `_xfer\B_to_C\...`, `_xfer\B_to_V\...`, `_xfer\B_to_lead_dev\counts\...` | not opened by the lead (keys, ids; counts folder is for the vekil audit) |

The three prompts files' SHA-256 values arrive in B_SIZES_CAUSAL.json; they fill the local arms prereg's TO_FILL
(section 3) and role R's subset check.

Time: phase 1 about 30 to 45 min (bundle fetch, about 108 MB of downloads, checks, counts, seal). Check launch
about 25 to 40 billed min including the environment build and loading the 189 MB training digest (about 0.5 to
0.9 USD). Phase 2 about 30 to 45 min (draws, two builds twice each with the offline tokenizer, prompts files,
subset). End to end about 2 to 2.5 hours from the phase 1 start if each step starts at once (BACK-TO-BACK-A):
placed by about 23:00 means prompts files about 01:00 to 01:30 on 3 December.

## 5. Conflicts and risks against the registration, the plan and the leakage record

1. CAUSAL_PROBE_LEAKAGE.md section 4 and ROLE_B section 4 still say both sides run on the laptop; D-1166 moved
   both to the rented A10. Decided and recorded, but the leakage record itself has no dated line saying so; the
   R2 request states the precedence. Suggest one dated line in CAUSAL_PROBE_LEAKAGE.md (no frozen row binds that
   file; check plan section 9 first, it is not in the table).
2. The lead's digests are rebuilt, not the 9 November ones: training digest 14 mix files and 64,439 rows where
   the record says 18 files and 63,861 rows (`mixes_A.txt` lost); FinDVer 255 files where the record says 256
   (72,117 rows, the same row count). Recorded in the 13:11 note; the leakage record's vekil audit (section 1 and
   the line "the vekil compares rows_per_file with each file's own count before the read") has still to run on
   the rebuilt digests and role B's counts before any read (local arms or cloud). Not a blocker for role B.
3. D-400 (one device for both sides): satisfied, both on an A10 GPU in the lead's launches; the training digest's
   recorded idle reading is "0 MiB in use, 0 percent". `leakage.embedding_sides_agree` decides on the instance.
4. The registration's (f) note (`--total-usd` not above 61.69) is superseded by D-1216 (160); role R's matter, not
   role B's; no change here.
5. The local arms prereg (DRAFT) section 3 wants role B's prompts files "restricted to the 294 ids, both forms".
   R2 produces the two full files (all arms) and the B1-only cloud subset, as the registration says; the
   both-forms 294 restriction is left to the local arms' own staging step (its TO_FILL). If the lead wants role
   B to make it in phase 2 to save a session, that is a change to R2 before placement, and the local arms prereg
   must name the script; not added here.
6. ALLOWED_STARTS.json: its first entry is ONE string of 225 start names joined by spaces; `role_starter.allowed`
   matches whole entries, so none of those 225 names (including the old `start_b_causal_prompts.cmd`) is allowed
   as written. The new names must be separate entries. The file itself is the lead's; nothing was changed.
7. Not verified by the helper (role folders not read): the bundle's bytes and hash in `causal_beta\`, that B's code
   store still holds d12da1cd, that role B's settings allow the downloads and `git bundle` commands, and that the
   pinned tokenizer's 8 files are in role B's offline cache (memory note: restore by revision if missing).
   role_start_check and role B's own step 0 catch the first three; a missing tokenizer stops phase 2 at step 6.
8. Not a conflict: the registration's 294-question sizes, seed 20261108, Corr2Cause development split and the
   draw rules are unchanged; nothing in R2 touches the prereg's frozen numbers.
