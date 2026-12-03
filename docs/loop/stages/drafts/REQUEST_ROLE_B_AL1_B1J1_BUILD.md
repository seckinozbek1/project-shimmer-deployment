# REQUEST_ROLE_B_AL1_B1J1_BUILD (AL1 route A, D-1222)

id: REQ-AL1-B1J1-BUILD-20261202
written: 2026-12-02 18:37 +0300 (lead helper, draft; not placed, not started)
answer_by: TO_FILL (the placing time from Get-Date plus 45 minutes; the first line of ACK within 5 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\AL1_B1J1\ACK-REQ-AL1-B1J1-BUILD-20261202.md` (one line: "taken" and the time from your own clock) before step 1. Make the folder first with the folder command below.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. Every Python script that may import torch runs through the wrapper: `py -3.12 -X utf8 <IN>\kmp_run.py <script> <args>` (it sets KMP_DUPLICATE_LIB_OK inside Python and runs the script unchanged). If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\AL1_B1J1\BLOCKED.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Do not print any statement text, prompt text, label, gold, key or reply. Your answer carries counts, names and digests only; copy every hash from this request character by character.

Purpose (D-1217, D-1222; pre-registration docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md, FINAL at 59779679, section 4: "B1, the bare model with the NEWPOOLS replay prompt", passes as NEW_SEMTAB_BIG's): the B1 prompts you staged for AL1 (REQ-AL1-DRAW-20261202 round 2, step 5) were built by `doc_judge.py build --b1` under its default G1 config (groups phi and qwen_tuned, Phi-3.5-mini and the tuned Qwen, 864 prompts, config_sha256 3a07d01a), not by the NEWPOOLS method (J1: groups judge_direct and judge_reason, both phi-4, form b1 only). The staging pinned only b1_prompt_sha256 ab607fd5, which is the same in both builds, so its check passed. This was the request's gap, not yours. The B1 arm is run again, B1 alone, on the 47 tables. This request rebuilds the 47 bundles' `b1\replay_prompts.json` by the NEWPOOLS method, `cloud_reference.build_gate_prompts` of the e9cccd28 tree, through the committed script `al1_b1j1_build.py`, and hands the new staged folder back. Every other file of the staged folder stays byte for byte. The lead builds no test prompts (H17).

## Inputs (IN = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_b1j1\inputs\`), by SHA-256 (any difference: STOP)

| File | SHA-256 |
|---|---|
| al1_b1j1_build.py (lead branch tools/, commit f9e23d63) | 20d32b3f8a15026788611fe6dc23af510c77c60ec5cadb4dd6fb37b09fda3382 |
| al1_b1j1_build_checks.py (same commit; 10 fixture checks on invented bundles and an injected build) | 77d9e814938e8cdf160cb11d77e6d95d7019c0fe608574125e6101dc9de9e1a9 |
| kmp_run.py (the wrapper of REQ-AL1-SCORE-20261202) | 74b2db86e21b4d1d1409935ff60eb6ae397de7126287d9c819631209d2cfff67 |

Your own files used (check before step 3; any difference: STOP):
- WORK = `<USER_HOME>\local\shimmer-roles\B\al1_work\`.
- SRC = `<WORK>\al1_staged_r2\` (47 bundles al1_001 to al1_047, 235 files) and LIST = `<WORK>\staged_digests.json`, SHA-256 ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57 (the list REQ-AL1-STAGED-20261202 round 2 checked; paths relative to SRC).
- Your code store with the e9cccd28 commit (the beta freeze 2 bundle of REQ-NEWPOOLS-BUNDLES step 0, ref `refs/remotes/lead/beta-freeze-2`).

## Steps

1. Inputs: check the three IN files with certutil. Then run once `py -3.12 -X utf8 <IN>\al1_b1j1_build_checks.py` and report every line; the last must be "all 10 checks ran clean". Else STOP.
2. Tree. Run, one at a time:
   - `git -C <your store> rev-parse refs/remotes/lead/beta-freeze-2` must print e9cccd287d64a628b7b1bc546bc901fdcb00941c. If the ref is missing, `git -C <your store> cat-file -t e9cccd287d64a628b7b1bc546bc901fdcb00941c` must print `commit`; else STOP.
   - `git -C <your store> worktree add --detach <WORK>\wt_b1j1_e9cccd28 e9cccd287d64a628b7b1bc546bc901fdcb00941c` (WT below). If `<WORK>\wt_b1j1_e9cccd28` exists already: STOP. Change no ref.
   - `git -C <WT> rev-parse HEAD` must print e9cccd287d64a628b7b1bc546bc901fdcb00941c.
   - certutil each of these four files of WT and report them (a CRLF checkout may give other bytes; the script compares them with CRLF read as LF and says so): `benchmark\baselines\cloud_reference.py`, `benchmark\baselines\doc_judge.py`, `benchmark\baselines\doc_judge_prompt_j1.json`, `benchmark\baselines\b1_prompt.json`.
3. Old list: certutil LIST (must be ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57). The script checks every listed file under SRC and that no other file sits in a bundle folder; you only report the digest here.
4. Build, once:
   `py -3.12 -X utf8 <IN>\kmp_run.py <IN>\al1_b1j1_build.py --tree <WT> --staged <SRC> --old-digests <LIST> --out <WORK>\al1_staged_b1j1 --record <WORK>\B1J1_BUILD.json`
   (all paths absolute). Record every printed line and the exit code. Expected lines: "tree e9cccd28 clean", "old staged list ead4362d: 235 files checked", "built 47 bundles: 216 items, 432 prompts; config 477fa07a; groups judge_direct,judge_reason; model unsloth/phi-4-bnb-4bit; form b1 only; b1 prompt ab607fd5", "judge_reason equal to the old phi b1 prompts: 216 of 216 (six fields 216); judge_direct six fields equal 0", "written 235 files (188 unchanged, 47 replay_prompts.json new); staged_digests.json sha256 ...", "record sha256 ...". Exit 2 ("al1_b1j1_build refused: ..."): record the refusal line, do not run it again, do not edit anything, write BLOCKED.md with it and go to step 7.
   What the script asserts (D-1222): the tree is e9cccd28 and clean; config_sha256 477fa07a0ac84cc5c99de18d5fd6d6f8d1421fac39e14c9d0dd3f3fdbebc5361; config groups exactly judge_direct and judge_reason, each model_id unsloth/phi-4-bnb-4bit; every prompt form b1; b1_prompt_sha256 ab607fd58393cd0e2a5f67968cd70d2568ba0de0f081b49af1c7500d5f40ccc2 in the new and the old file; one prompt per item and group; 47 bundles, 216 items, 432 prompts; and every judge_reason prompt byte-equal to the old file's phi form-b1 prompt of the same item on every field but prompt_id and group (216 of 216).
5. Hand the folder over. DST = `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\AL1_B1J1\al1_staged_b1j1\`; it must not exist (else STOP). One `py -3.12 -c` call: `shutil.copytree(r'<WORK>\al1_staged_b1j1', r'<DST>')`. One more: `shutil.copy2(r'<WORK>\B1J1_BUILD.json', r'<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\AL1_B1J1\B1J1_BUILD.json')`.
6. Check DST: the file count is 236 (235 listed plus staged_digests.json); every file listed in DST's `staged_digests.json` has that SHA-256; DST's `staged_digests.json` SHA-256 equals the one step 4 printed; no file is named `answer_key.json` and no file name contains `key`, `gold` or `label`. Compute the folder digest of DST (SHA-256 over the lines "relative path with forward slashes TAB sha256 LF" of all files sorted by relative path) with one `py -3.12 -c` call and report it. Report the SHA-256 of the copied B1J1_BUILD.json.
7. Hand-back to `_xfer\B_to_lead_dev\AL1_B1J1\`: `AL1_B1J1_RESULT.md` (every check line of step 1, the step 2 outputs and four file digests, the step 3 digest, every printed line and the exit code of step 4, the step 6 counts and digests) and `DONE.json` with `{"status": "DONE" or "BLOCKED", "staged_digests_sha256": "...", "record_sha256": "...", "folder_digest": "...", "files_total": <n>, "tables": 47, "items": 216, "prompts": 432, "reason_equal": <n>, "time": "..."}`. Never copy a prompt text, a statement text, labels, gold, keys or the bundle-to-id map anywhere else. Keep WT as it is.
8. STOP. Do nothing further.

---

## Notes for the lead (not part of what role B reads; cut at this heading when placing)

- Place only when the route is open: D-1222 condition 1 is about money and the launch, not the build; the build is unpaid and may be placed now so the staged folder is ready when the money condition holds.
- L1. Copy into `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_b1j1\inputs\`, write-only, SHA-256 MATCH after copy: `tools/al1_b1j1_build.py` and `tools/al1_b1j1_build_checks.py` from commit f9e23d63 (blob bytes, LF), and `external/s05/AL1_20261202/score_inputs/kmp_run.py`. Place this request (cut here) as `..\al1_b1j1\REQUEST_ROLE_B_AL1_B1J1_BUILD.md`, answer_by from Get-Date. Grep the placed copy for `=TRUE py` and any other env prefix. The lead never reads anything under `_xfer\lead_to_B` back.
- L2. Start file `docs/loop/private/role_starts/start_b_al1_b1j1_build.cmd`, CRLF, 20 lines, each a separate line (none joined: checked line by line from this block, 20 CRLF, no lone LF, each line starting with its own command word; the CRLF copy written from this block had SHA-256 b99755edd28380b0ef69d47d05783ae286cf2838570c5d0fc7d45645e5b7b974), text below; then `py -3.12 -X utf8 tools/loop/role_start_check.py docs/loop/private/role_starts/start_b_al1_b1j1_build.cmd` must PASS (it also checks the request's commands against role B's settings: `git -C ... worktree add --detach`, `git -C ... cat-file -t`, the kmp_run line and certutil must be ALLOWED; a NOT ALLOWED line goes into the settings before placing, or the request is changed), then role_starter.
- L3. On the hand-back: `py -3.12 -X utf8 tools/al1_b1j1_launch_plan.py staged --expect-digests <staged_digests_sha256 of DONE.json>` (the lead-side check: the hand-back folder against its list and against the old list ead4362d in `_xfer\B_to_lead_dev\AL1_STAGED\al1_staged_r2`; J1 metadata, phi-4, form b1, judge_reason metadata and user_sha256 equal to the old phi b1 prompts; 47 bundles, 216 items, 432 prompts). Then the launch steps of AL1_B1J1_LAUNCH_STEPS_20261202.md.
- Lesson for round 2 (D-1222): a staging request pins config_sha256 and the groups, not only b1_prompt_sha256.

Start file text (`start_b_al1_b1j1_build.cmd`; modelled on start_b_al1_staged.cmd):

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_al1_b1j1_guard.txt"
rem Role B session AL1_B1J1_BUILD (D-1217, D-1222, AL1 route A): rebuild the 47 AL1 tables' B1 replay prompts in the declared J1 form at e9cccd28 with cloud_reference.build_gate_prompts through al1_b1j1_build.py (config 477fa07a, judge_direct and judge_reason on phi-4, form b1 only, 432 prompts, b1 prompt ab607fd5, judge_reason equal to the old phi b1 prompts) and hand the new staged folder back; counts and digests only; unpaid, no model call.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\al1_b1j1\REQUEST_ROLE_B_AL1_B1J1_BUILD.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_b1j1\inputs\al1_b1j1_build.py (echo al1_b1j1_build.py missing: stop & echo %DATE% %TIME% al1_b1j1_build.py missing>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_b1j1\inputs\al1_b1j1_build_checks.py (echo al1_b1j1_build_checks.py missing: stop & echo %DATE% %TIME% al1_b1j1_build_checks.py missing>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\al1_b1j1\inputs\kmp_run.py (echo kmp_run.py missing: stop & echo %DATE% %TIME% kmp_run.py missing>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\AL1_STAGED\DONE_R2.json (echo AL1_STAGED round 2 hand-back missing: stop & echo %DATE% %TIME% AL1_STAGED DONE_R2 missing>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\AL1_B1J1\DONE.json (echo AL1_B1J1 DONE exists already: stop & echo %DATE% %TIME% AL1_B1J1 DONE exists already>>"%~dp0b_al1_b1j1_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_al1_b1j1_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_b1j1\REQUEST_ROLE_B_AL1_B1J1_BUILD.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_AL1_B1J1_BUILD.json" 2> "%~dp0session_err_B_AL1_B1J1_BUILD.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_al1_b1j1_exit.txt"
```
