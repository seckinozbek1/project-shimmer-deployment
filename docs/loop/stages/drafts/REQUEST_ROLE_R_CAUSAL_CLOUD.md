# DRAFT request to role R: the causal probe's cloud reference column, four paid parts (not sent)

Written 2026-11-30 by a lead helper. Not placed, not started, PAID. The lead places this file and the verified git
bundle of step 0 under `_xfer\lead_to_R\causal_beta\` only after (1) role B's `BCAUSAL_DONE.json` reads DONE and role
V's check of B's sample is clean, and (2) the FOR_SECKIN approval of step 1 holds. The lead does not write
ALLOWED_STARTS.json from this draft, and starts the session through tools/loop/role_starter.py (role_start_check
PASS, at most two role sessions at once).

written: (set by the place script from the clock)
answer_by: (set by the place script: written plus 120 minutes)

UPDATED 2026-12-03 00:56 +0300 (lead helper, D-1262): the subset is 269 prompts (CLadder 144, Corr2Cause 125), not
294, because the Corr2Cause development file holds no child-class record (role B's BCAUSAL_DONE.json of 00:42,
CAUSAL_MANIFEST 7ef83871...; D-1262 reads the registration's sizes as "up to"). Role B's hand-back in
`_xfer\B_to_R\`: `causal_cloud_b1_subset.json` SHA-256
`725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02` (1,374,048 bytes) and
`CAUSAL_CLOUD_SUBSET_MANIFEST.json` SHA-256 `01a451ea6065c18c262ee6952d753ff93af65a4cc2f516dd51be4c0d1d60d4ce`
(374 bytes, `prompt_count` 269; only these values were read). The four parts, the 4.99 caps and the chunk of 74 are
unchanged: parts 1 to 3 ask 74 prompts each and part 4 the last 47. Worst case 269 x 0.060 = 16.14 USD (D-1216's
17.64 was for 294), expected about 269 x 0.0118 = 3.2 USD. Code, runner, commit 7b3f0357 and every digest below are
unchanged (the causal files are byte-equal at 7b3f0357 and the lead tip f5df0867; the plan's 35 section 9 rows hold at
both, checked 3 Dec 00:55).

RE-BOUND 2026-12-02 (lead helper, D-1224; replaces the e0f72699 re-bind of D-1216, which replaced 6ae0a04f of
D-1190): the code store commit is now the lead commit `7b3f035798b668a01f1c2929fb483d7729b40f87` (branch
lead/night-20261119), not c5c18f93, 6ae0a04f or e0f72699. Three frozen files differ from the registration's section
(e) table, and nothing else:

| File | Git blob at 7b3f0357 | SHA-256 (LF) at 7b3f0357 | Registration (e) | Why |
|---|---|---|---|---|
| `benchmark/baselines/cloud_reference.py` | `28e6a8eacf5abaa92997906fd5322f47ef4c0d2e` | `018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41` | 3177ff94, 11a8ea21... | 30cde59b: the "Onay: kural 4, D-<number> (<time>)" line accepted beside "Seckin: evet", exactly one of the two |
| `benchmark/baselines/causal_probe_cloud_budget.json` | `9cc9ceff67cb5ab99f532344c9890451c330e783` | `1385fa0cec3d8eb83700ea7e28a030beeffceec82432ca6b3233efd1743cde78` | c3743323, 283a6ae9... | D-1216: `total_usd` 61.69 to 160.00 (D-1130, the API ceiling), since the store's spend had passed 61.69 |
| `benchmark/baselines/causal_probe_cloud.py` | `1c42a2313abae09f777abbf1c7682972b14e2c57` | `503baa0c754f05c7b47eceb439bdcd59cc31f4af10268ac962af42b338d236c2` | 62fa716e, b9d7f4d7... | D-1224: role R's store form (`open-role-r` for the lead, the role arguments of `run` for R); the lead's form and every measurement rule unchanged |

The plan's section 9 table at 7b3f0357 carries all three new digests; all 35 rows hold at that commit
(`scripts/causal_probe_checks.py` PASS, 38 proofs), and the other 9 rows of (e) are unchanged. No prompt, model,
decoding, cap, chunk rule or scoring changes. Where the registration's (e) rows, its evet-only wording, its "spent +
20.00, not above 61.69" note or its "each part opens its own spend intent and close line in the shared store" (now:
the lead opens each part's intent there and closes it from R's spend file, section 0) differ, this request wins for
these points; nothing else of the registration changes. The registration file at 7b3f0357 still has SHA-256 (LF)
`56d9897d49817c3057f3b55c06ead74e13ff9577d19bbe349bdfc5248e624e4a`.

Registration: `docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md` on lane/causal-beta, commit
`c5c18f936e8bdec04f050bb3211b55574a324f8b`, file SHA-256 (LF)
`56d9897d49817c3057f3b55c06ead74e13ff9577d19bbe349bdfc5248e624e4a`. Read it, and `CAUSAL_PROBE_ROLE_R.md` and plan
section 4.3, at that commit. This request replaces ROLE_R's section 2 chunking (900 and the rest) with the
registration's four parts of at most 74 prompts; where they differ, the registration wins.

Answer-by: all four parts and `RCAUSAL_CLOUD_DONE.json` by the answer_by time above (placement plus 2 hours); each part is minutes of calls (74 calls, seconds each). A stop (chunk, cap,
provider error, a refused check) is reported at once by the same file with the part number and counts only.

## 0. Code store first

The verified git bundle `shimmer_causal_cloud.bundle` (`<LEAD_BUNDLE_BYTES>` bytes, SHA-256 `<LEAD_BUNDLE_SHA256>`; built at
placement with `git bundle create` of the one ref below, a complete history, no prerequisite commit) sits beside
this request. It holds the one ref `refs/heads/xfer/causal-cloud-7b3f0357`
(`7b3f035798b668a01f1c2929fb483d7729b40f87`; the earlier bundles of c5c18f93, 6ae0a04f and e0f72699 are not used
here). In R's own code store (a new empty `git init` folder if R has none), in order: check size and SHA-256 (a
mismatch is a STOP); `git bundle verify <bundle>` (non-zero exit is a STOP, report the exit code only);
`git fetch <bundle> refs/heads/xfer/causal-cloud-7b3f0357:refs/remotes/lead/causal-cloud`;
`git rev-parse refs/remotes/lead/causal-cloud` must print the commit above, else STOP; then a detached worktree of
it as `R\code\`. Every command runs with `py -3.12 -I` from `R\code\`.

**The spend store and FOR_SECKIN.md (D-1219 item 3, D-1224): R reaches neither.** R's tree is its own clone, so
the main checkout's `docs\loop\private\` is not reachable from it, and the runner's role form refuses to run where
it is (`causal_probe_cloud.lead_store_reachable`). No `SHIMMER_MAIN_CHECKOUT` is set in R's start file. The store's
two lines per part are the lead's:

- **Before placement, the lead** opens the four parts' intents in the main checkout, one after another, each with
  `py -3.12 -X utf8 benchmark/baselines/causal_probe_cloud.py open-role-r --cap-usd 4.99 --total-usd <LEAD_TOTAL_USD>
  --seckin-approved "<step 1.3 heading text>" --run-folder cloud_causal_subset`. Each call checks the approval in
  FOR_SECKIN.md, the part's cap against `--total-usd` less every closed spend and open cap in the store (the
  registration's check), and the API room, then writes one intent line and prints `role_run_id`, `budget_left_usd`
  (4.99) and `chain_run_ids_before` (part 1 none, part 2 part 1's id, and so on). The lead writes the four printed
  lines unchanged into `_xfer\lead_to_R\causal_beta\R_PARTS.json` (`{"parts": [<line 1>, ..., <line 4>]}`) and a
  copy of the FOR_SECKIN heading with its one approval line, nothing else of the file, as
  `_xfer\lead_to_R\causal_beta\for_seckin_copy.md`.
- **R** runs each part in the role form (section 2), which opens no intent and writes the part's close line
  (counts, cost, run id, folder name, model id, approval heading, key source name; no prompt, item or reply) to a
  new file of R's own, `R\handback\causal_spend_part<k>.jsonl`.
- **After R's DONE, the lead** copies each spend file into `docs\loop\private\cloud_reference_handed_back\` and
  closes its intent with `py -3.12 -X utf8 tools/loop/cloud_reference_spend.py append-handed-back <that file>`, which
  refuses a run id the lead never opened, a run counted already and a spend above the intent's 4.99 (then flagged at
  the top of FOR_SECKIN.md). Until every handed-back file is appended, every lead paid run and instance launch
  refuses (`lead_may_spend`), so the lead appends at once. An intent whose part never ran (R stopped before it) stays
  held and counted until the lead records it; R reports it by part number.

## 1. Before any request (stop on any failure)

1. The files named in the registration's section (e) have its git blob ids and LF SHA-256 at the fetched commit,
   except the two rows the RE-BOUND table above replaces, which have that table's values; the plan's section 9
   digests hold (CRLF folded to LF; 35 rows).
2. `CAUSAL_CLOUD_SUBSET_MANIFEST.json` has SHA-256 `01a451ea6065c18c262ee6952d753ff93af65a4cc2f516dd51be4c0d1d60d4ce`;
   `_xfer\B_to_R\causal_cloud_b1_subset.json` has the SHA-256 that manifest records, which is
   `725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02`; and
   `py -3.12 -I -c "import sys; sys.path.insert(0,'benchmark/baselines'); import causal_probe; print(len(causal_probe.load_prompts(sys.argv[1])))" <file>`
   prints the manifest's prompt count, 269. Print nothing else of either file.
3. **Approval, written by the supervisor, never by the lead or R.** The lead puts a heading in
   `docs/loop/private/FOR_SECKIN.md` naming this run (its time in the heading, once in the file), stating: the
   model (the registry's cloud reference seat, resolved live), the prompt count (269, one B1-form prompt each),
   the four parts and their caps (4 x 4.99 USD, 19.96 USD in all, worst case 16.14 USD, expected about 3.2 USD
   at the plan's per-prompt figure), the 20 USD limit (decision G-20261130-1329), and that the probe's items go
   to the provider (D-S35 against D-S102 item 2). Beneath it the lead writes exactly one line,
   `Onay: kural 4, D-1216 (<time>)`, the standing approval of RULES_20261201 rule 4 (spend within the 750 USD hard
   limit approved, never asked; D-1127: each step up to 50 USD; each part's cap is 4.99 USD). The lead never writes
   "Seckin: evet" for him; that line exists only if the supervisor writes it after Seckin's own word, and then the
   runner refuses two lines. The heading is
   `## <date> <time> +0300: ONAY causal cloud read (CLadder 144 + Corr2Cause 125, 269 prompts, 4 parts x cap 4.99)`
   and `--seckin-approved` is the text after the time. The heading and the line stay one pair, once in the file.
   R reads only the lead's copy, `for_seckin_copy.md`; the runner proceeds only when exactly one of the two lines
   exists under exactly one such heading in it, and R never edits it. One heading covers the four parts (a resume
   of one run under one approval, D-401 item 3a); each part still has its own intent line (opened by the lead,
   `R_PARTS.json`), its own run id and its own cap, and its own close line (R's spend file, appended by the lead).
4. The deprecations page reading, `<url>, <YYYY-MM-DD>, not deprecated`, taken that day by R.
5. The prices-source text names the recorded row (`benchmark/baselines/cloud_reference_prices.json`:
   `https://platform.claude.com/docs/en/about-claude/pricing`, read 2026-11-09); the runner refuses prices unequal
   to the row (claude-opus-4-8, 5 and 25 USD per million at the time of writing).
6. `--total-usd` is `<LEAD_TOTAL_USD>` (written by the place script: the store's spent plus open caps read just
   before the lead opened the four intents, plus 20.00, at most 160.00; D-1216. At 3 Dec 00:49 that was 97.44 +
   2.00 + 20.00 = 119.44). The runner refuses a part whose cap does
   not fit that figure less every earlier closed spend and open cap in the store, and refuses any figure above the
   budget file's 160.00; the store's own API ceiling (160, warning 150) is checked beside it. The same figure serves
   all four parts. The lead's `open-role-r` makes the store check for each part before placement (four caps of 4.99,
   19.96, fit the 20.00 margin in turn); R's role form checks the figure against the budget file's 160.00 and each
   part's cap against its `budget_left_usd` in `R_PARTS.json`. R does not change the figure.
7. `R_PARTS.json` holds four lines, each with `role_run_id` (`role-c-` and 12 hex), `cap_usd` 4.99,
   `budget_left_usd` 4.99, `run_folder` `cloud_causal_subset`, and `chain_run_ids_before` naming exactly the earlier
   parts' ids in order; else STOP.

## 2. The run: four parts, one folder

Folder: `R\cloud_causal_subset` (outside the repository; the runner refuses one inside it). Part 1:

    py -3.12 -I benchmark/baselines/causal_probe_cloud.py run --prompts <_xfer\B_to_R\causal_cloud_b1_subset.json> --out <R>\cloud_causal_subset --cap-usd 4.99 --total-usd <LEAD_TOTAL_USD> --input-per-mtok 5 --output-per-mtok 25 --prices-source "https://platform.claude.com/docs/en/about-claude/pricing, 2026-11-09" --deprecation-checked "<reading of step 1.4>" --seckin-approved "ONAY causal cloud read (CLadder 144 + Corr2Cause 125, 269 prompts, 4 parts x cap 4.99)" --chunk-prompts 74 --role-run-id <part 1 role_run_id> --budget-left-usd 4.99 --chain-run-ids --spend-file <R>\handback\causal_spend_part1.jsonl --for-seckin <_xfer\lead_to_R\causal_beta\for_seckin_copy.md>

Parts 2, 3 and 4 are the same command in the same folder with that part's `--role-run-id`, its
`--chain-run-ids <the ids R_PARTS.json lists for it, space separated>` and its own new spend file
(`causal_spend_part<k>.jsonl`), each one after the previous part's `cloud_pass.json` and spend file are written:
each asks only the prompts not yet answered, in file order (part 4 asks the last 47 of 269). Every part prints counts and timings only. Do not open a reply, a prompt or an audit
file. If a part stops before its chunk is complete (provider error, cap, a refused chunk check), repeat that part
once as written, never with a changed cap or chunk, and report the stop. A refusal of `--chunk-prompts 74` (the
runner computes the worst case on the real file) is reported with the figure; R then takes the largest chunk the
runner accepts and reports it, and the caps and the 269 questions stay. R never raises a cap above 4.99, never
starts a fifth part, and never sends a prompt outside the subset file.

## 3. What goes where

- The pass folder `R\cloud_causal_subset` (`replay_measurement.json`, `audit\model_replies\`, `cloud_pass.json`) to
  `_xfer\R_to_C\`, unread, with a copy of `cloud_pass.json` only to `_xfer\R_to_lead_dev\` (counts, cost, resolved
  model id and the run ids; no prompt, no reply).
- The spend files `R\handback\causal_spend_part1.jsonl` to `part4` (one line each, written by the runner, never
  edited) to `_xfer\R_to_lead_dev\`, with each file's SHA-256 in `RCAUSAL_CLOUD_DONE.json`. A part repeated after a
  stop takes a new spend file only if the lead opened a new intent for it; otherwise R reports the stop and waits.
- `_handoff\RCAUSAL_CLOUD_DONE.json`: status word, time, per part `answered`, `of`, `spent_usd_this_pass`, and the
  total answered of 269. A read not fully answered is "incomplete: n of N", never complete. Then STOP.

## 4. What must never come back to the lead

No prompt text, no reply text, no item id or source id, no answer key (R holds none), no key value or credential
file content. The lead reads `RCAUSAL_CLOUD_DONE.json` and `cloud_pass.json` figures only, and role C's later
builder-safe summary.

## 5. What role R never does

No read of a reply, no change to the subset file, the runner, its declaration or ceiling, no send without the
recorded approval of step 1.3, no part beyond the four, no second approval claimed from any file but the
lead's copy of FOR_SECKIN.md, no run id but the ones in `R_PARTS.json`, no path into the main checkout, nothing
written in the repository, no ALLOWED_STARTS.json, no key printed, logged or copied.

## 6. Forecast

Four parts of 74, 74, 74 and 47 calls (about 20 to 40 minutes in all), about 3.2 USD expected, 16.14 USD worst
case, each part below 5 USD; about 45 minutes of one role session.

## Notes for the lead

Cut here by the place script (`place_causal_cloud_r.py` in the lead's scratchpad); placement steps:
`docs/loop/stages/drafts/CAUSAL_CLOUD_R_PLACE_STEPS_20261203.md`.

## 7. For the lead only: start file text

`docs/loop/private/role_starts/start_r_causal_cloud.cmd`, written CRLF from the block below, 22 lines, each a
separate line (none joined: checked line by line, 22 CRLF, no lone LF, each line starting with its own command
word). The role folder `shimmer-roles\R`, its rules file `ROLE_R.md` and its settings `role_settings_R.json` are
the names this draft assumes; `py -3.12 -X utf8 tools/loop/role_start_check.py <the .cmd>` checks that they exist
and that the request's commands (`git bundle verify`, `git fetch`, `git rev-parse`, `git worktree add --detach`,
`certutil -hashfile`, `py -3.12 -I benchmark/baselines/causal_probe_cloud.py run ...`) are ALLOWED by the settings;
a FAIL is fixed in the names or the settings before placing, never by editing this request's commands. No
`SHIMMER_MAIN_CHECKOUT` line (D-1219 item 3); `SHIMMER_CONFIG_PATH` names the key file's path only (the runner's
`agent_wrapper.load_api_keys` reads it; no value appears anywhere). Started only through tools/loop/role_starter.py.

```
@echo off
echo %DATE% %TIME% started>"%~dp0r_causal_cloud_guard.txt"
rem Role R session CAUSAL_CLOUD (CAUSAL_PROBE_BETA_PREREG_20261130 (f) and (g), D-1216, D-1224, D-1262: 269 prompts): four paid parts of causal_probe_cloud.py in role R's store form at 7b3f0357; the lead opened the four intents (R_PARTS.json) and closes them from R's spend files; counts and cost only.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set PYTHONDONTWRITEBYTECODE=1
set SHIMMER_CONFIG_PATH=<USER_HOME>\local\api_keys\config.py
cd /d <USER_HOME>\local\shimmer-roles\R
if not exist ..\_xfer\lead_to_R\causal_beta\REQUEST_ROLE_R_CAUSAL_CLOUD.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_R\causal_beta\shimmer_causal_cloud.bundle (echo git bundle missing: stop & echo %DATE% %TIME% bundle missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_R\causal_beta\R_PARTS.json (echo R_PARTS.json missing: stop & echo %DATE% %TIME% R_PARTS missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_R\causal_beta\for_seckin_copy.md (echo approval copy missing: stop & echo %DATE% %TIME% approval copy missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_R\causal_cloud_b1_subset.json (echo subset file missing: stop & echo %DATE% %TIME% subset missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\R_to_lead_dev (echo _xfer\R_to_lead_dev missing: stop & echo %DATE% %TIME% R_to_lead_dev missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if not exist ..\_xfer\R_to_C (echo _xfer\R_to_C missing: stop & echo %DATE% %TIME% R_to_C missing>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if exist ..\_handoff\RCAUSAL_CLOUD_DONE.json (echo RCAUSAL_CLOUD_DONE.json exists already: stop & echo %DATE% %TIME% DONE exists already>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
if exist handback\causal_spend_part1.jsonl (echo a part 1 spend file exists already: stop & echo %DATE% %TIME% spend file exists>>"%~dp0r_causal_cloud_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0r_causal_cloud_exit.txt"
claude -p "Read ROLE_R.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_R\causal_beta\REQUEST_ROLE_R_CAUSAL_CLOUD.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_R" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_R" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\R_to_C" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\R_to_lead_dev" --append-system-prompt-file ROLE_R.md --settings role_settings_R.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_R_CAUSAL_CLOUD.json" 2> "%~dp0session_err_R_CAUSAL_CLOUD.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0r_causal_cloud_exit.txt"
```
