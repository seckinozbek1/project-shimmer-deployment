# REQUEST_ROLE_B_CDFRESH_SCORE_N20 (DRAFT, not placed, not started)

Written 2026-12-02 by a lead helper for docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md (FINAL, SHA-256
79e25a12326cbb7b72743770f0f961f80656aa6e861cc6e969c21ae36ee99766, D-1223) sections 3, 4, 6, 8, 9.5, 9.7 and 12, and
D-1231 (N fixed 20). Modelled on REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md and REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET.md
(format), REQUEST_ROLE_B_NEWPOOLS_FULL.md and REQUEST_ROLE_B_KG_ABLATION.md (scorer bundle, B3 and B1 inputs, quote
read through rows_capture.py), REQUEST_ROLE_B_SEMTAB_CLOUD_READ_R2.md (cloud read with the lead-tip prompts file) and
REQUEST_ROLE_B_AL1_SCORE_R4.md (run folders handed over as `light_run_summary.json`, `plan.json` and `results\`).
Placed only at or after the read time 2026-12-02 23:19:57 +0300. Nothing here was read, launched, placed or scored.

id: REQ-CDFRESH-SCORE-N20-20261202
written: TO_FILL (the lead writes the time from Get-Date in the same command that places the file; never before 2026-12-02 23:19:57 +0300)
answer_by: TO_FILL (the placing time from Get-Date plus 90 minutes; the first line of ACK within 10 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_SCORE_N20\ACK-REQ-CDFRESH-SCORE-N20-20261202.md` (one line: "taken" and the time from your own clock) before step 1. Make the folder first with the folder command below.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per
Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command
(KMP_DUPLICATE_LIB_OK=TRUE is set by your start file). Give git the folder with `git -C <absolute path>` and give
every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>',
exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256`
(path in double quotes) or one `py -3.12 -c` call. If a single command is still refused, write the refused command
and the refusal text to `_xfer\B_to_lead_dev\CDFRESH_SCORE_N20\BLOCKED.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep
its rules. Run each command as written, once, from the absolute path given. Do not print or open any reply, label,
gold row, key, answer, prompt or document text, and never print an item or document id. Your answer carries counts,
figures, bundle names and digests only; copy every hash from this request character by character. A STOP at any step
is itself the result: write the step and the reason in CDFRESH_SCORE_N20_RESULT.md and DONE.json and end; do not
retry, edit or delete anything to get past it.

## Purpose

The one read of the ContraDoc near-copy run (prereg sections 4, 6 and 8, rule 15 dated exception): three arms on the
first 20 documents of `cd_fresh_60` (bundles `cd_fresh_60_01` to `cd_fresh_60_20`), reading `np_cd_first20`, set
`cd_fresh_60_first20` (your CDFRESH_CLOUD_SUBSET set file, SHA-256 51b31926...):

| Arm | What | Rows from |
|---|---|---|
| (d) quote-checked Shimmer, the headline | B3 at e9cccd28 composed with B1 by quote_read.build_quote_arm (dab9b6f4) through fallback_read_v2 (195b5ceb) | rows_capture.py (54b7d954), arm `d_quote_fallback` |
| B1, bare model | B1 at e9cccd28, the pinned B1 prompt | rows_capture.py, arm `b_b1` |
| cloud reference | judge_reason, 20 calls, run once by the lead (D-1231), exit 0, 20 of 20 sent | cloud_rows_capture.py (6d572295), arm `e_cloud` |
| pipeline alone | B3 without composition, beside, never the headline | rows_capture.py, arm `a_shimmer` |

N is 20, fixed at launch by the start file (D-1231: m1 launch_intent 20:39:57 = T0, m2 20:41:50; read time
23:19:57). The run is the two machines m1 (`cd_fresh_60_01` to `_10`) and m2 (`_11` to `_20`). Two later machines
(m3 `_21` to `_30`, m4 `_31` to `_40`) ran to their own end and are not part of this run: none of their files is
handed to you, and documents `_21` to `_60` are not read in any form. There is no plain Shimmer run on this set
(rule 22); write that in one line under the table.

Order (prereg 12.2, launch steps section 7): first the faults line from run metadata only (step 4), then the three
readings (steps 6 to 8), then the paired comparisons, the per-class figures and the budgeted accuracy (steps 9 to
11). The outcome words are fixed once, here, on the documents copied at the read time; anything finishing later is
not in this read (rule 13; a later line, if any, is a separate request).

## Lead steps before placing (the lead does these; you do not)

L1. At or after the read time 23:19:57, copy as they stand, bytes unchanged, regular files only, no link:
    - of each of the two run folders `output\light_runs\<run id>\` of m1 and m2 (the run ids are printed at the end of
      `output\light_runs\CD_FRESH_logs\m1.log` and `m2.log`), only `light_run_summary.json`, `plan.json` and
      `results\` to `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_score_n20\runs\m1\<run id>\` and
      `...\runs\m2\<run id>\`. A file not present at the copy (a chunk not back) is simply absent; the lead writes
      which. RUN_ID_M1: TO_FILL. RUN_ID_M2: TO_FILL.
    - the session `output\light_runs\CD_FRESH_session\batch\`, only the entry folders whose name ends in
      `_cd_fresh_60_NN_B3` or `_cd_fresh_60_NN_B1` with NN 01 to 20, each with all its files, to
      `...\cdfresh_score_n20\session\batch\` (same folder names). Entries of `_21` to `_40` (m3, m4) are not copied.
      Entry count copied: TO_FILL (40 expected when both machines are back).
    - for each of the 20 bundles, the B1 prompts file `<bundle>/replay_prompts.json` from the `items.tar.gz` of the
      run folder that ran it (m1: 01 to 10, m2: 11 to 20), to `...\cdfresh_score_n20\prompts\<bundle>_replay_prompts.json`
      (the reader's `finished_pass` refuses a pass whose measurement `prompts_sha256` differs from that file).
    - the cloud arm folder `output\cloud_reference\cd_fresh_20_judge_reason\` (whole folder, `replay_measurement.json`
      and `audit\`) to `...\cdfresh_score_n20\cloud\cd_fresh_20_judge_reason\`; and the prompts file the cloud run
      used, `output\cloud_reference\cd_fresh_prompts\first20_lead_tip.json` (SHA-256
      8b2e232650495545d34cbf6c205e736a3734ab34e921575ad83fc8e0baa2b8b8, D-1231), to
      `...\cdfresh_score_n20\cloud\first20_lead_tip.json`. CLOUD_RUN_FILES: TO_FILL (file count of the copy).
    - `external\s05\CD_FRESH_60\score\cloud_rows_capture.py` (SHA-256
      6d572295e887b6da84b7089ec237123f01c3299b9567a3af4f9d593ca540d463) and `cloud_rows_capture_checks.py` (SHA-256
      e7fb9ade485808b124eb97a4c946b434aee7a6e264cffecb8eb0743cdefbee25) to `...\cdfresh_score_n20\tools\`.
    Copy time: TO_FILL (from Get-Date in the copying command).
L2. Scorer bundle: `git bundle create` of ref `refs/heads/xfer/cdfresh-score-37ffeb70` at commit
    37ffeb70608496fbf4750423933e503e36f131d8 (tree 34e05725c517faaf9fbc7996446a2a042aa449a5) with prerequisite
    6111bb50bf58a0501e7ab32c2b0e6b9c7ed72b88 (held by your store since REQ-BUDGETED-NP-20261202), `git bundle verify`
    clean, copied to `...\cdfresh_score_n20\shimmer_cdfresh_score.bundle`. BUNDLE_SIZE_BYTES: TO_FILL.
    BUNDLE_SHA256: TO_FILL.
L3. `...\cdfresh_score_n20\MANIFEST.json`, written last: the copy time of L1, the run ids, and the relative path,
    `bytes` and `sha256` of every file of L1 and L2. MANIFEST_SHA256: TO_FILL. MANIFEST_FILES: TO_FILL.
L4. The lead never reads anything under `_xfer\lead_to_B` back, and has opened no reply, interim score or answer of
    this set. One re-placement at most, for a mechanical fault, and only before any figure was printed (prereg 4).

## Inputs (IN = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_score_n20\`), by SHA-256 (any difference: STOP)

| Input | SHA-256 or count |
|---|---|
| `IN\MANIFEST.json` | TO_FILL, listing TO_FILL files |
| `IN\shimmer_cdfresh_score.bundle` | TO_FILL bytes, TO_FILL |
| `IN\tools\cloud_rows_capture.py` | 6d572295e887b6da84b7089ec237123f01c3299b9567a3af4f9d593ca540d463 |
| `IN\tools\cloud_rows_capture_checks.py` | e7fb9ade485808b124eb97a4c946b434aee7a6e264cffecb8eb0743cdefbee25 |
| `IN\cloud\first20_lead_tip.json` | 8b2e232650495545d34cbf6c205e736a3734ab34e921575ad83fc8e0baa2b8b8 |
| `IN\cloud\cd_fresh_20_judge_reason\` | every file as MANIFEST.json lists it (TO_FILL files) |
| `IN\runs\m1\TO_FILL_RUN_ID\`, `IN\runs\m2\TO_FILL_RUN_ID\` | `light_run_summary.json`, `plan.json`, `results\`, as MANIFEST.json lists them |
| `IN\session\batch\` | TO_FILL entries (40 expected), as MANIFEST.json lists them |
| `IN\prompts\` | 20 files `cd_fresh_60_NN_replay_prompts.json`, as MANIFEST.json lists them |

Your own files (report each SHA-256; do not edit):
- the first-20 set file of your CDFRESH_CLOUD_SUBSET hand-back,
  `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\cloud\cd_fresh_60_first20\set_ids.json`,
  SHA-256 51b319269d00a98dd7facd964f40f36c737aab6d8a5dcdf3b1add27c85805219 (called SET20 below), and
  `MANIFEST_CDFRESH_CLOUD_SUBSET.json` beside it, 603ee7921364a27b9dab8ed65406499292cb624f5da9a3d9dd346aa07aa3c518;
- your CDFRESH_DRAW material: `MANIFEST_CDFRESH.json` b572027690d0db641fd5279f0435ab9bcc7871005b291d77ab14d1b147dd4f61,
  your bundle-to-id map and your keys of `cd_fresh_60` (sealed pool; never printed, never into `_xfer`);
- `rows_capture.py` 54b7d954aa02f5069bfc0fcac0b7091388ee6e08f3dc20a930683ded31d80ecb, the copy in your NEWPOOLS_FULL
  work folder (copy it, bytes unchanged, into WORK below and check the copy again).

WORK = `<USER_HOME>\local\shimmer-roles\B\cdfresh_score_n20\` (must not exist before step 1; make it there).

## Steps

1. Code store: your own store (the one of BUDGETED_NP). The bundle `IN\shimmer_cdfresh_score.bundle` must have the
   size and SHA-256 of the inputs table (else STOP). `git bundle verify` it (non-zero: STOP, report the exit code).
   `git fetch <bundle> refs/heads/xfer/cdfresh-score-37ffeb70:refs/remotes/lead/cdfresh-score`.
   `git rev-parse refs/remotes/lead/cdfresh-score` must print 37ffeb70608496fbf4750423933e503e36f131d8 and
   `git rev-parse refs/remotes/lead/cdfresh-score^{tree}` 34e05725c517faaf9fbc7996446a2a042aa449a5 (else STOP). Make a
   new detached worktree of it in an empty folder of your own, called SCORE_WT, LF bytes (autocrlf off), no local
   edit, no other ref changed. Your earlier worktrees stay as they are.
2. Hashes in SCORE_WT (any difference: STOP, no score):
   - benchmark/baselines/newpools_read.py e2b8ba296885f28d7a61e28340ee3f7100b71576320cc06cff1ee4e9fd1e861f
   - benchmark/baselines/newpools_read_checks.py ffe41327044b42dd0bf32be124d341be6f53232aa3c0775f8751a9895a46f862
   - benchmark/baselines/cd_fresh_paired.py 6850889997a46358a39aca316065e483980efc26b56efe60291a72b6d8300894
   - benchmark/baselines/cd_fresh_paired_checks.py a291a51db40c24c34634585d09745dc997ab45257afa46aa81b59372bc5a1cdf
   - benchmark/baselines/cd_fresh_classes.py 6ebf84dc6c328c9398dc6a51a1943bba25763a2effca66109809f5efc17a7bb4
   - benchmark/baselines/cd_fresh_classes_checks.py c4b3e80f3c5f3d14f133a86cf247e523167132a58bd62f736cc542aea37c2dad
   - benchmark/baselines/kg_paired.py cafd29d3d66e01ebe0c6576d21676672ed6792972208a9d94671d36353e5e1f8
   - benchmark/baselines/fallback_read_v2.py 195b5ceb76b7fcc561c5a69c49601c2081f41772d8f943d0df56d5bf0bd89cea
   - benchmark/baselines/fallback_read_v2_checks.py 882d58fecc9f71b43427be185fdb8e6eacadbe2235e2dce813d0b9b22c096be8
   - benchmark/baselines/fallback_read.py 21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa
   - benchmark/baselines/quote_read.py dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc
   - benchmark/baselines/quote_read_checks.py 081a275bd2bad0fd19eff61a3b994536f0919ddf397fd2fa65e33f7a0bc3074c
   - benchmark/baselines/beta_read.py eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67
   - benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957
   - benchmark/baselines/budgeted_score.py a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34
   - benchmark/baselines/budgeted_score_checks.py e3b53c31cadc88914ecf551ec910b6bf0b759ec4ca847e5046aca3ffe6bcf0b6
   - config/cloud_reference_sets.json 63933df58408f7935f17f9587641664ca9cd875291de8e2c5192ff214c8ca68a
   - tools/miss_diagnosis.py 505d9d724a6ac48987f96154f659cb381f14eee54928ca2043458083cf3448b8
   - tools/loop/shared_paths.py 7f25cfadc54053b28ec16b098f3172b10bda4502549a5e3dea9bc9dc3053270c
   Then the inputs: every file of `IN\MANIFEST.json` by `sha256` and `bytes`, 0 missing and 0 unlisted under `runs\`,
   `session\`, `prompts\`, `cloud\` and `tools\`; the two tools and the prompts file by the inputs table; your own
   files above. Report the copy time and the entry count of `session\batch\`. Check that `<WORK>\rows_capture.py`
   is 54b7d954... after the copy.
3. Fixture proofs, once each, from SCORE_WT (each through `py -3.12 -X utf8`; report each last line; a failed check:
   STOP, no read):
   - `benchmark\baselines\newpools_read_checks.py`: "all 120 checks ran clean";
   - `benchmark\baselines\cd_fresh_paired_checks.py`: "all checks ran clean (46, all 5 neutralised failed, restored passed)";
   - `benchmark\baselines\cd_fresh_classes_checks.py`: "all checks ran clean (26, all 5 neutralised failed, restored passed)";
   - `benchmark\baselines\budgeted_score_checks.py`: "all checks ran clean";
   - `<IN>\tools\cloud_rows_capture_checks.py <SCORE_WT>`: "all checks ran clean (17, both neutralised failed, restored passed)".
4. Faults, from run metadata only (prereg 12.2, D-1214 point 2; reads only `light_run_summary.json`, the `plan.json`
   beside it and the session's entry folders, never a reply), once:

```
py -3.12 -X utf8 <SCORE_WT>\benchmark\baselines\cd_fresh_paired.py faults --expect-machines 2 --summary <IN>\runs\m1\<RUN_ID_M1>\light_run_summary.json --summary <IN>\runs\m2\<RUN_ID_M2>\light_run_summary.json --session <IN>\session --bundles cd_fresh_60_01,cd_fresh_60_02,cd_fresh_60_03,cd_fresh_60_04,cd_fresh_60_05,cd_fresh_60_06,cd_fresh_60_07,cd_fresh_60_08,cd_fresh_60_09,cd_fresh_60_10,cd_fresh_60_11,cd_fresh_60_12,cd_fresh_60_13,cd_fresh_60_14,cd_fresh_60_15,cd_fresh_60_16,cd_fresh_60_17,cd_fresh_60_18,cd_fresh_60_19,cd_fresh_60_20 --out <WORK>\FAULTS_N20.json
```

   Record both printed lines (the count line and every `fault:` line) and the file's SHA-256. A summary path that
   does not exist is passed as written (the script counts it as not back). Then, through your bundle-to-id map, write
   the item ids of `never_run_bundles` to `<WORK>\NEVER_RUN_LOCAL.txt` as one comma-separated line (empty when none);
   print only its count. Any fault (a chunk not back by the read time, a machine type other than gpu_1x_a10, a run
   or plan commit other than e9cccd28) makes every comparison "not a reading": go on, the figures are still computed
   and shown (rule 20), and step 9 gets `--faults <WORK>\FAULTS_N20.json`. Also report, from each
   `light_run_summary.json`, `machine.instance_type`, `remote_exit`, `commit` and `timing.stopped_at_deadline`, and
   from each `plan.json` its `commit` (fields only).
5. Inputs of the three readings (WORK only; never into `_xfer`):
   - B3 run map: exactly as step 4 of REQ-NEWPOOLS-AFTER-20261202, for each B3 entry (arm "B3" in `seal_entry.json`)
     of `IN\session\batch\`: `tools/miss_diagnosis.py resolve_run(<entry folder>, <new empty folder of your
     own>\<entry folder name>)` from SCORE_WT, bundle name to document id through your own map, written to
     `<WORK>\B3_RUNS_N20.json` `{<document id>: <absolute run_dir>}`. Refuse and STOP when a bundle name has no id,
     two entries map to one document, a bundle is outside `cd_fresh_60_01` to `_20`, or a document id is not in SET20.
     Print counts only: B3 entries, runs found, entries with no run. Do not open any file inside a run folder.
   - B1 passes: as step 5 of REQ-NEWPOOLS-AFTER-20261202, each B1 entry unpacked with a plain tar extraction into a
     new empty folder of your own; RUN is `<unpacked>\evidence\b1\groups`; PROMPTS is
     `IN\prompts\<bundle>_replay_prompts.json`. Pre-check each pair without opening a reply (`replay_measurement.json`
     `complete` true and `prompts_sha256` equal to the PROMPTS file's SHA-256); a pair that fails is left out and
     counted (that document has no B1 reply and counts as the reader counts a missing pass); never edit a file to make
     it pass. Report pairs used and left out, and the machine type counts per arm from `seal_entry.json` (names and
     counts only).
   - Document texts for the quote check: `<WORK>\doc_text_n20\`, for each of the 20 bundles a copy of its own context
     file `workload\context\<file>.md` from your CDFRESH_DRAW staging, checked against MANIFEST_CDFRESH.json, each
     copy named `<set document id>.md` (20 files; names equal SET20's document ids). Never a key, never a
     reviewed_document.md.
   - Keys: the key paths of the 20 documents from your sealed pool, one key per document, in the form
     `keys_by_document` reads; never printed.
   - `<WORK>\PLAN_N20.json` = `{"sets": [{"reading": "np_cd_first20", "set_file": <SET20>, "keys": [...], "b3_runs":
     "<WORK>\\B3_RUNS_N20.json", "b1_pass": [[PROMPTS, RUN], ...], "doc_text_dir": "<WORK>\\doc_text_n20"}]}` (no
     `b3_session` key). Report its SHA-256.
   - Gold and tier map for the per-class figures (prereg 12.5): once, from SCORE_WT, the gold of each SET20 item
     through the one key reader exactly as step 5 of REQ-BUDGETED-NP-20261202 does (benchmark `contradoc`, set file
     SET20, the plan's keys), and its tier (0, 1 or 2) from your CDFRESH_DRAW records; written to
     `<WORK>\GOLD_N20.json` `{<item id>: {"gold": <label>, "tier": <tier>}}`. STOP when an item gets no gold or two.
     Print only: 20 items, the count per class (16 and 4 expected), the count per tier and class (14 and 2 in tier 1,
     2 and 2 in tier 2, none in tier 0, as your PREFINAL_COUNTS hand-back gave).
   - `<WORK>\NOT_SURE_FORMS.json` = `{"B3": {"present": false, "option_sha256": null}, "B1": {"present": true,
     "option_sha256": "06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31"}, "cloud": {"present": true,
     "option_sha256": "06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31"}}` (prereg 12.6, your 18:17
     hand-back).
   - Check that none of these exist in WORK yet: `N20_QUOTE_REPORT.json` and its `.k1.log`, `ROWS_N20_LOCAL.jsonl`,
     `N20_CLOUD_REPORT.json` and its `.k1.log`, `ROWS_N20_CLOUD.jsonl` and its `.gate.json`, `N20_PAIRED.json`,
     `N20_CLASSES.json`, `ROWS_N20_BUDGETED.jsonl`, `N20_BUDGETED_REPORT.json`.
6. The local reading, once (k = 1; the reader logs its k1 line before any score), from SCORE_WT with
   SHIMMER_MAIN_CHECKOUT unset:

```
py -3.12 -X utf8 <WORK>\rows_capture.py <SCORE_WT> fallback_read_v2 np_cd_first20 <WORK>\ROWS_N20_LOCAL.jsonl newpools quote read --plan <WORK>\PLAN_N20.json --k 1 --out <WORK>\N20_QUOTE_REPORT.json
```

   Record every printed line (counts and figures only), the (d) arm's kept and taken counts by relation as
   quote_read prints them, rows_capture's count line (rows by arm and reason), the k1 line's time and set_sha256
   (must be SET20's 51b31926...), the exit code, and the report's and rows file's SHA-256 and size. Exit 4 or 2, or a
   rows_capture refusal: record it and the lines printed before it, do NOT run it again; the local arms then go to
   steps 9 to 11 as refused (write the refusal where their figures would stand, rule 20) and this counts as a STOP
   for "not a reading" (prereg section 4 point 1).
7. The cloud reading, once (k = 1), from SCORE_WT. KEYS are the `keys` list of `<WORK>\PLAN_N20.json`, in that order,
   each as its own argument (never printed):

```
py -3.12 -X utf8 <IN>\tools\cloud_rows_capture.py <SCORE_WT> <WORK>\ROWS_N20_CLOUD.jsonl e_cloud cloud --reading np_cd_first20 --set-file <SET20> --keys KEYS --cloud-prompts <IN>\cloud\first20_lead_tip.json --cloud-reason <IN>\cloud\cd_fresh_20_judge_reason --k 1 --out <WORK>\N20_CLOUD_REPORT.json
```

   Record every printed line, the k1 line's time and set_sha256, the exit code, the SHA-256 and size of the report,
   the rows file and `<WORK>\ROWS_N20_CLOUD.jsonl.gate.json`, and the gate file's counts (items, unanswered, the
   floor, held or passed, unanswered the reply reader called abstain): a gate line beside the cloud figure, never in
   its place (prereg 12.4). A non-zero exit: record it, do NOT run it again; the cloud arm goes to steps 9 to 11 as
   refused, written where its figures would stand.
8. Row check, counts only: the local rows file holds arms a_shimmer, b_b1, c_fallback and d_quote_fallback, each with
   20 rows (or fewer only where your step 5 counts say a document has no run), every row carrying `reading`
   `np_cd_first20`; the cloud rows file holds 20 rows of arm e_cloud with `benchmark` `np_cd_first20`. Print per arm
   N and the count of each reason (local) or outcome (cloud). Any other shape: write it, do not edit, go on (step 9
   refuses on its own if the shape is wrong).
9. Paired comparisons (prereg section 4 and 12.2), once. `<NEVER_RUN_LOCAL>` is the line of step 4's file (give
   `--never-run-local ""` when empty); add `--faults <WORK>\FAULTS_N20.json` only when step 4 listed a fault, and
   `--not-a-reading "<reason>"` only when step 6 or 7 refused (reason as recorded):

```
py -3.12 -X utf8 <SCORE_WT>\benchmark\baselines\cd_fresh_paired.py --reading np_cd_first20 --local <WORK>\ROWS_N20_LOCAL.jsonl --cloud <WORK>\ROWS_N20_CLOUD.jsonl --expect-n 20 --set-ids <SET20> --never-run-local <NEVER_RUN_LOCAL> --out <WORK>\N20_PAIRED.json
```

   Record every printed line: the count line, the three comparison lines ((d) against B1, (d) against cloud, B1
   against cloud: difference in points, 95 percent percentile interval, discordant counts, McNemar p, the word), each
   "beside it" line, and a "not a reading" line if printed; the exit code and the output's SHA-256. Exit 4: record
   the refusal text, do not run it again.
10. Per-class figures (prereg 9.5, 12.5 to 12.7), once:

```
py -3.12 -X utf8 <SCORE_WT>\benchmark\baselines\cd_fresh_classes.py --reading np_cd_first20 --local <WORK>\ROWS_N20_LOCAL.jsonl --cloud <WORK>\ROWS_N20_CLOUD.jsonl --set-ids <SET20> --expect-n 20 --gold <WORK>\GOLD_N20.json --expect-counts 16,4 --not-sure-forms <WORK>\NOT_SURE_FORMS.json --never-run-local <NEVER_RUN_LOCAL> --out <WORK>\N20_CLASSES.json
```

    Record every printed line (per arm: label counts, C, W, A, F per class, recall per class as "k of n", balanced
    accuracy, accuracy, majority floor 0.80 and minority floor 0.20, the floor line, the tier split, the budgeted
    accuracy with the not-sure line), the exit code and the output's SHA-256.
11. Rule 21, once. First run once a small script of your own, from SCORE_WT, that writes
    `<WORK>\ROWS_N20_BUDGETED.jsonl`: for every row of `ROWS_N20_LOCAL.jsonl` (all four arms) `{"item_id", "arm",
    "outcome", "gold", "benchmark": "np_cd_first20"}` with the outcome from `cd_fresh_classes.local_outcome(reason,
    b1_reason or else shimmer_reason)` (imported from SCORE_WT, never mapped by hand) and the gold from GOLD_N20.json;
    then the 20 cloud rows reduced to the same keys, outcome as the capture wrote it, gold from GOLD_N20.json. A
    document listed in NEVER_RUN_LOCAL gets no local row. STOP when an item appears twice in one arm. Print per arm N,
    C, W, A, F. Then:

```
py -3.12 -X utf8 <SCORE_WT>\benchmark\baselines\budgeted_score.py score --rows <WORK>\ROWS_N20_BUDGETED.jsonl --seed 20261202 --gold-upper-bound --batch-out <WORK>\N20.human_batch.jsonl --key-out <WORK>\N20.human_key.private.json --out <WORK>\N20_BUDGETED_REPORT.json
```

    First scores under rule 21, not post hoc (prereg section 4). Record every printed line and the exit code. If the
    batch has rows, copy the batch file (no key) to `_xfer\B_to_lead_dev\ESCALATION\BATCH_CDFRESH_N20.jsonl` blind,
    as BATCH_NP was (no arm, gold, reason or score); if that file exists already, skip the copy and say so.
12. Hand back to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_SCORE_N20\`:
    `CDFRESH_SCORE_N20_RESULT.md`, counts and figures only, in this order:
    - steps 1 to 3 results; step 4's lines and fields per run (instance type, remote exit, commit, stopped at
      deadline, plan commit) and the never-run count; step 5 counts and digests; the exact command lines of steps 4,
      6, 7, 9, 10 and 11 with key paths left out; each exit code; each k1 line's time and set_sha256; every output's
      SHA-256 and size.
    - One table, one row per arm ((d), B1, cloud, pipeline alone), columns: full-coverage accuracy (n 20), N, C, W,
      A, F, coverage, F count, never run (time cut), per-class recall (positive k of 16, negative k of 4), balanced
      accuracy, BA at 5 percent (and 0 and 10), selective accuracy, escalation rate, strict accuracy, effective
      reliability, F rate. Rule 20: every arm gets a number; a refused reading is written where its figure would
      stand, with the refusal text beside it.
    - Beside every figure, a gate line (rule 20; never in its place): coverage, F count, cap kills or never-run
      count, late items (any entry not back at the copy), the faults line of step 4, the tier split (tier 1: 14
      positive and 2 negative; tier 2: 2 and 2; tier 0: none) with "most negatives sit in tier 2, so the tier split
      and the negative recall rest on the same few documents", and the near-copy counts of prereg section 2 from your
      CDFRESH_DRAW records (per tier: candidates sharing a source group with a used document, candidates at 8-word
      shingle containment of at least 0.5; for the first 20 if your records allow, else the draw's counts, labelled
      so).
    - Under the table: the three comparison lines of step 9 with their words; the fixed sentence beside every
      comparison: "At this N a shown difference means one arm is no better than always answering the majority label;
      "no difference shown" does not mean equal."; the line "The three comparisons are one family, each read at 0.05,
      uncorrected for the three."; beside the (d) figure: "Selected on these test sets, after their results were
      seen; it is at the bare model's level, not shown above it, and part of its answers are the bare model's." with
      the kept and taken counts of step 6; the alpha line beside every figure: "alpha: ContraDoc 0.875, 7 of 8 items,
      Wilson 95 percent [0.529, 0.978]"; the label on every figure: "never read by any arm, but from the same
      ContraDoc source groups as read documents (tier 1) or flagged near-copies of them (tier 2): not a held-out
      claim; pilot; positives 16 of 20 at this N (53 of 60 in the draw), so accuracy alone is misleading; per-class
      figures beside it"; for every arm at or below the majority floor 0.80, the floor line as printed; beside every
      budgeted accuracy: "the not-sure forms differ (B3 none; B1 and cloud the same option 06be3f2d), so budgeted
      accuracy is not like for like"; the line "No plain Shimmer run on this set (rule 22)"; and "smallest visible
      difference at N 20 is 30 points (prereg 9.2); the cloud arm is a reference, never a bar".
    - The escalation batch's row count and SHA-256 (or "no rows").
    Then `DONE.json` beside it, written last: `{"status": "DONE" or "STOPPED", "stopped_at_step": null or N,
    "faults": N, "never_run_local": N, "exit_code_faults": N, "exit_code_local_read": N, "exit_code_cloud_read": N,
    "exit_code_paired": N, "exit_code_classes": N, "exit_code_budgeted": N, "result_sha256": "<SHA-256 of
    CDFRESH_SCORE_N20_RESULT.md>"}`. Copy no report JSON, rows file, plan, run map, gold or tier map, key, never-run
    list, faults file (it names bundles only, but it stays in WORK) or any id into `_xfer`.
13. STOP. Do nothing further. Never: open an answer key except through the pinned readers named here and the one key
    reader of step 5 (gold map); print or copy a reply, prompt, document text, label, gold or id; re-run any scoring
    command, any light run, any cloud call or any machine; read anything of `cd_fresh_60_21` to `_60`; edit or delete
    any input. The look counter of reading `np_cd_first20` is 1 after this request (local and cloud reads are the one
    look of the read time). Say nothing stronger than the interval allows: no "passed", "met" or "beaten".

---

## Notes for the lead (not part of what role B reads; cut at this heading when placing)

- Place only at or after the read time 23:19:57 (prereg 6, D-1231), after L1 to L3, every TO_FILL filled (run ids
  from the end of m1.log and m2.log, copy time, entry count, cloud file count, bundle size and SHA-256, manifest
  SHA-256 and file count, written and answer_by from Get-Date). Write the placing into DECISIONS with the request's
  SHA-256. Grep the placed copy for `=TRUE py` and any other env prefix (memory: role env prefix refused).
- Copy only what L1 names. Of m3's and m4's run folders and session entries (`_21` to `_40`) nothing is copied; their
  machines run to their own end and are not read (D-1231, prereg 12.3).
- The bundle: `git branch xfer/cdfresh-score-37ffeb70 37ffeb70608496fbf4750423933e503e36f131d8`, then
  `git bundle create <IN>\shimmer_cdfresh_score.bundle xfer/cdfresh-score-37ffeb70 ^6111bb50bf58a0501e7ab32c2b0e6b9c7ed72b88`
  and `git bundle verify` (not pushed). 37ffeb70 (18:34, TO_FILL 8 filled, before any launch or reply) holds every pinned scorer
  (newpools_read e2b8ba29, cd_fresh_paired 68508899 with checks a291a51d, cd_fresh_classes 6ebf84dc with checks
  c4b3e80f, config 63933df5, gate_score 74d6c3d0, budgeted_score a668d50f, quote_read dab9b6f4, fallback_read_v2
  195b5ceb, beta_read eed0f5d1); checked by `git show 37ffeb70:<path> | sha256sum` on 2 Dec. The lead tip holds the
  same blobs; any later commit with equal blobs serves too, if its id and tree replace the two values in step 1.
- If m1 or m2 is not back at the read time, still copy what exists and place: step 4 lists the fault and every
  comparison reads "not a reading" with the figures shown (prereg 12.2). Its entries arriving later go to a separate
  later-line request (rule 13), never into this read.
- Start file `docs/loop/private/role_starts/start_b_cdfresh_score_n20.cmd`, CRLF (memory: LF-only exits 255), text
  below; add it to ALLOWED_STARTS.json; role_start_check PASS (the request's commands against role B's settings),
  then tools/loop/role_starter.py (at most two role starts at once).

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_cdfresh_score_n20_guard.txt"
rem Role B session CDFRESH_SCORE_N20 (CONTRADOC_FRESH_PREREG_20261202 FINAL 79e25a12, sections 4, 6, 8 and 12; D-1223, D-1231): faults from run metadata, then the local quote read and the cloud read of np_cd_first20 (k = 1), the paired comparisons, the per-class figures and the budgeted accuracy; counts, figures and digests only; unpaid, no model call, no network.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\cdfresh_score_n20\REQUEST_ROLE_B_CDFRESH_SCORE_N20.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\cdfresh_score_n20\MANIFEST.json (echo manifest missing: stop & echo %DATE% %TIME% MANIFEST missing>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\cdfresh_score_n20\shimmer_cdfresh_score.bundle (echo scorer bundle missing: stop & echo %DATE% %TIME% scorer bundle missing>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
if not exist ..\_xfer\lead_to_B\cdfresh_score_n20\tools\cloud_rows_capture.py (echo cloud_rows_capture.py missing: stop & echo %DATE% %TIME% cloud_rows_capture.py missing>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET_DONE.json (echo CDFRESH_CLOUD_SUBSET hand-back missing: stop & echo %DATE% %TIME% CDFRESH_CLOUD_SUBSET DONE missing>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\CDFRESH_SCORE_N20\DONE.json (echo CDFRESH_SCORE_N20 DONE exists already: stop & echo %DATE% %TIME% CDFRESH_SCORE_N20 DONE exists already>>"%~dp0b_cdfresh_score_n20_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_cdfresh_score_n20_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_score_n20\REQUEST_ROLE_B_CDFRESH_SCORE_N20.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_CDFRESH_SCORE_N20.json" 2> "%~dp0session_err_B_CDFRESH_SCORE_N20.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_cdfresh_score_n20_exit.txt"
```

### Files the lead copies, and where (all under `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_score_n20\`)

| Source (main checkout) | Destination subfolder | Note |
|---|---|---|
| `output\light_runs\<RUN_ID_M1>\light_run_summary.json`, `plan.json`, `results\` | `runs\m1\<RUN_ID_M1>\` | m1, cd_fresh_60_01 to _10 |
| `output\light_runs\<RUN_ID_M2>\light_run_summary.json`, `plan.json`, `results\` | `runs\m2\<RUN_ID_M2>\` | m2, cd_fresh_60_11 to _20 |
| `output\light_runs\CD_FRESH_session\batch\<NN>_cd_fresh_60_{01..20}_{B3,B1}\` as at the read time | `session\batch\` | 40 entries expected; no _21 to _40 entry |
| `cd_fresh_60_{01..20}/replay_prompts.json` from each run folder's `items.tar.gz` | `prompts\<bundle>_replay_prompts.json` | added: the B1 reader needs them (conflict 2 below) |
| `output\cloud_reference\cd_fresh_20_judge_reason\` (whole) | `cloud\cd_fresh_20_judge_reason\` | cloud arm, 20 of 20 |
| `output\cloud_reference\cd_fresh_prompts\first20_lead_tip.json` (8b2e2326) | `cloud\` | added: the prompts the cloud run used (conflict 3 below) |
| `external\s05\CD_FRESH_60\score\cloud_rows_capture.py` (6d572295) | `tools\` | by hash before the read |
| `external\s05\CD_FRESH_60\score\cloud_rows_capture_checks.py` (e7fb9ade) | `tools\` | added: the 17 fixture proofs of step 3 |
| scorer bundle of 37ffeb70 (L2) | `shimmer_cdfresh_score.bundle` | added: role B's store holds no commit with newpools_read e2b8ba29 or cd_fresh_paired/classes (conflict 4 below) |
| `MANIFEST.json` (written last) | root | every file above by bytes and SHA-256 |
| this request, notes cut | root, `REQUEST_ROLE_B_CDFRESH_SCORE_N20.md` | |

### Conflicts found while drafting (for the lead to accept or change)

1. "m3 and m4 ran past T0 + 5": only m4 did (launch_intent 20:45:40, 5.7 minutes). m3's launch_intent (20:43:46,
   3.8 minutes) was inside T0 + 5; it is out of the run because N falls to the largest declared reading whose
   documents were all launched in time and there is no reading for 30 documents (prereg 12.3, D-1231). The outcome
   is the same (m3 not read); the wording in records should say so.
2. The copy list "only light_run_summary.json, plan.json and results\" carries no B1 prompts. The reader's
   `finished_pass` needs each B1 pass's `replay_prompts.json`, which sits in the run folder's `items.tar.gz` (checked
   by member names only: `cd_fresh_60_01/replay_prompts.json` and so on); NEWPOOLS_AFTER L1 copied them the same
   way. Added as `prompts\`.
3. The cloud read needs `--cloud-prompts` equal to the file the run used. D-1231 ran on the lead-tip rebuild
   `first20_lead_tip.json` (8b2e2326), not role B's 9075d316, so role B's own file would not match the measurement's
   prompts_sha256. Added as `cloud\first20_lead_tip.json` (as SEMTAB_CLOUD_READ shipped b1_prompts_lead_tip.json).
4. Role B's newest scorer worktree known here (budgeted_np_score_wt at 6111bb50) holds newpools_read b99a3b9e and
   config 1ed5c193, which refuse np_cd_first20, and no cd_fresh_paired.py or cd_fresh_classes.py. A scorer bundle of
   37ffeb70 (prerequisite 6111bb50) is added; the prereg's section 8 and 12.1 pins all hold at 37ffeb70.
5. "The session as it stands at the read time": the session folder is shared by all four machines, so a whole copy
   would hand role B the entries of `_21` to `_40`, which prereg 12.3 says are not part of the run "whatever it
   returns". The draft copies only the entries of `_01` to `_20`; cd_fresh_paired's faults mode reads only the
   bundles named, so this changes no figure.
6. rows_capture.py 54b7d954 is a role-side file not in the repository; this helper could not check that it passes an
   `np_cd_first20` reading through unchanged (it took np_cd, np_st and np_sem before). Prereg 8 names it for this
   read. If it refuses, step 6 records the refusal (a mechanical fault: the one re-placement of prereg 4 is allowed
   before any figure).
