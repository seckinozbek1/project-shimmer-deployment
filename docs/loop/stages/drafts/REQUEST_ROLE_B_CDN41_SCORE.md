# REQUEST_ROLE_B_CDN41_SCORE (DRAFT, not placed, not started)

Written 2026-12-03 by a lead helper for docs/loop/stages/drafts/CONTRADOC_NEWSHIMMER_PREREG_20261203.md (FINAL, SHA-256
65cb32ddae4ebadeae38aad931764d1acd7bdfdbeb2f823c70dd06955da6c950, commit fd3b2054 with addendum A1, D-1287), section
8.1 steps S1 to S12 in their order, with sections 5, 6 and 8. Modelled on REQUEST_ROLE_B_CDFRESH_SCORE_N20.md (scoring
format) and REQUEST_ROLE_B_CDFRESH_N41_COUNTS_STAGE.md (paths, pinned-runner rule of D-1271). The run is done (D-1287
and the Result lines after it): m1 `light-20261203T092129-35ecbe91` and m2 `light-20261203T092316-35ecbe91`, both
remote_exit 0, 14 of 14 arm-items clean, no retry; the cloud run `cd_n41_14_judge_reason` complete, 14 of 14, no
`_r2`. The stopped folder `light-20261203T091518-35ecbe91` (09:15, stopped before any item ran, D-1286) is never
copied. Placed only at or after the read time. Nothing here was read, placed or scored.

id: REQ-CDN41-SCORE-20261203
written: TO_FILL (the lead writes the time from Get-Date in the same command that places the file)
answer_by: TO_FILL (the placing time from Get-Date plus 60 minutes; the first line of ACK within 10 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDN41_SCORE\ACK-REQ-CDN41-SCORE-20261203.md` (one line: "taken" and the time from your own clock) before S1. Make the folder first with the folder command below.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per
Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command
(KMP_DUPLICATE_LIB_OK=TRUE is set by your start file; SHIMMER_MAIN_CHECKOUT and BSCORE_CODE stay unset). Never set
GIT_DIR. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Every Python
command runs through `py -3.12 -X utf8`. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute
path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>"
SHA256` (path in double quotes) or one `py -3.12 -c` call. Your settings refuse a command line that names a full
prompts file (D-1271): no command below names one; the cloud prompts file is checked and used only inside the pinned
runner `n41_cloud_read.py` (S2, S7), and never by certutil, Read or any command of your own. If a single command is
still refused, write the refused command and the refusal text to `OUT\BLOCKED.md` and stop.

Time limits: your start file sets BASH_MAX_TIMEOUT_MS; honour it. Run every step in the foreground with a Bash timeout
up to that limit, never in the background.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep
its rules. Run each command as written, once (a non-zero exit is recorded, not re-run; prereg 8.1). Do not print or
open any reply, label, gold row, key, answer, prompt or document text, and never print an item or document id or a
per-document label or outcome. Your answer carries counts, figures, file names and digests only; copy every hash from
this request character by character. A STOP at any step is itself the result: write the step and the reason in
`OUT\CDN41_SCORE_RESULT.md` and `OUT\DONE.json` (status STOPPED) and end; do not retry, edit or delete anything to get
past it.

## Paths (every one absolute; written out in full in the commands below)

| Name | Path |
|---|---|
| R | `<USER_HOME>\local\shimmer-roles` |
| IN (prereg `<IN>`) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score` |
| WORK (prereg `<WORK>`; a new folder of your own, must not exist before S1) | `<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score` |
| SCORE_WT (prereg `<SCORE_WT>`; a new detached worktree, S1) | `<USER_HOME>\local\shimmer-roles\B\code_cdn41_score` |
| BSCORE (prereg `<BSCORE>`; the lead's copy of score_untouched.py 159553d9 and bscore_common.py 8db8f31c, checked in S2) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools` |
| SET14 (prereg `<SET14>`; your CDFRESH_N41_STAGE set file, 3d04511a1fcf7c77213a6b41aafbd4d852aae7593fbf3986e0c39c890c93080e) | `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json` |
| STAGED (prereg `<STAGED>`) | `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged` |
| M1 (prereg `<M1>`, the first run of m1, cd_fresh_60_41 to _47) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\m1\light-20261203T092129-35ecbe91` |
| M2 (prereg `<M2>`, the first run of m2, cd_fresh_60_48 to _54) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\m2\light-20261203T092316-35ecbe91` |
| M1R, M2R (prereg `<M1R>`, `<M2R>`; no retry ran, so the absent path, which does not exist) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\none` |
| CLOUD (prereg `<CLOUD>`) | `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\cloud\cd_n41_14_judge_reason` |
| CLOUDR (prereg `<CLOUDR>`) | none: the cloud retry did not run, no `_r2` folder is placed |
| OUT (hand-back) | `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDN41_SCORE` |

Arms (prereg 8.1): `a_shimmer` = pipeline alone (B3 without composition, beside, never the headline);
`d_quote_fallback` = (d) quote-checked Shimmer, the headline; `b_b1` = B1, bare model; `e_cloud` = cloud reference.
`c_fallback` is not a reported arm: no figure, no missing list, no budgeted row.

Missing arm or document (rule 20): no step STOPs because a machine is not back or a document has no run or reply.
Such documents go through the scorers' `--missing-*` lists and count F at N 14. When a whole arm has no rows, its
figures are fixed by arithmetic, no scorer call for that arm: C 0, W 14, A 0, F 14, full-coverage accuracy 0, BA 0,
coverage 0, written with the reason; S7b writes its placeholder rows file for S9 and S10 (prereg 8.1, the missing-arm
paragraph, applies word for word).

## What the lead placed in IN (written at the read time; any difference: STOP)

| File | Bytes | SHA-256 |
|---|---|---|
| `shimmer_cdn41_score.bundle` (ref `refs/heads/xfer/cdn41-score-afe646b6` at afe646b6ea48115135e358e4b2efdab6aaadfa62, prerequisite 31c856c3b6a3d5dc93df5f08813cb94b155bf5bb, which you hold as `refs/remotes/lead/n41-31c856c3` since CDFRESH_N41_STAGE) | 16,018 | `4d892b77697bd8d244141c4a47b3add18a457e4607e43ad2874fed2c5b17487a` |
| `tools\n41_checks.py` (the S2 check, pinned) | 8,881 | `fdd7594377783ee6aa18bac9697bdfc036d7b3790dbc26454869c9eab728f027` |
| `tools\n41_select.py` (prereg text, byte for byte) | 1,146 | `7ef57ad7b6cb2e4c962f160841c1d0f0c8c8720d7b8c4941429eb1721f58398b` |
| `tools\n41_faults.py` (prereg text) | 1,900 | `986e94fafb998dbafa86c5dd741ba9c11fc161ec4c16728ab6550be1cb4973f7` |
| `tools\n41_inputs.py` (prereg text) | 4,079 | `5ccb378e0b07712ac2e34be2c88cba6dc925a252c8df676b092905f08f83527c` |
| `tools\n41_missing.py` (prereg text) | 1,549 | `583b3ace7d450c43a74a5a59e55accf0c1a5d80fbb9356677846120fb1c22b86` |
| `tools\n41_budgeted_rows.py` (prereg text) | 1,861 | `f152a7046f3beeabe23a8326be18beaa9bd342ef429649f93b4de25df8064693` |
| `tools\n41_cloud_read.py` (pinned runner of S7, D-1271) | 2,767 | `e5997d4b1ae3d2a86925287400570098f6a6da486dd2a0036416b21892318c8a` |
| `tools\score_untouched.py` (BSCORE) | 43,548 | `159553d98685412e68cd833b93b19164beda0671de692408ea2a300aca2b18ab` |
| `tools\bscore_common.py` (BSCORE) | 9,341 | `8db8f31c6ee421b635feb47096e49f7dbb0e83ce015b07cbc9a6f7dd473579f7` |
| `cloud\b1_prompts.json` (the prompts file the cloud run used; checked only inside n41_cloud_read.py) | as MANIFEST.json lists it | `0d92661cfaccc95148219662c686f49fd6e990d5ee23a21747b2d4b26886bea8` |
| `cloud\cd_n41_14_judge_reason\` (the whole cloud run folder) | 15 files, as MANIFEST.json lists them | |
| `runs\m1\light-20261203T092129-35ecbe91\`, `runs\m2\light-20261203T092316-35ecbe91\` (`light_run_summary.json`, `plan.json`, `results\` only) | as MANIFEST.json lists them | |
| this request | | |
| `MANIFEST.json` (written last: `copy_time`, `run_ids`, and `files` [{path, bytes, sha256}] of every file above) | | report its SHA-256 |

The two-line checks before S1: `certutil -hashfile` of the bundle and of `tools\n41_checks.py` must equal the table
(the other tools are checked by n41_checks.py in S2).

## Steps (prereg 8.1, in this order)

S0 is the lead's (placing, above). Then:

**S1. Code store.** Your own store (the one holding `refs/remotes/lead/n41-31c856c3`). One command each:
- `git -C <code store> bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\shimmer_cdn41_score.bundle` (non-zero: STOP, name a missing prerequisite by its commit id);
- `git -C <code store> fetch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\shimmer_cdn41_score.bundle refs/heads/xfer/cdn41-score-afe646b6:refs/remotes/lead/cdn41-score`;
- `git -C <code store> rev-parse refs/remotes/lead/cdn41-score` must print `afe646b6ea48115135e358e4b2efdab6aaadfa62`, and `git -C <code store> rev-parse refs/remotes/lead/cdn41-score^{tree}` must print `d03e0e446135055615c493c1e394f612da861412` (else STOP);
- a new detached worktree of it at SCORE_WT, LF bytes (autocrlf off for that worktree), no local edit, no other ref changed (`git -C <code store> -c core.autocrlf=false worktree add --detach <USER_HOME>\local\shimmer-roles\B\code_cdn41_score refs/remotes/lead/cdn41-score`). If the folder exists, its HEAD must be afe646b6 and `git status --porcelain` empty, else STOP.
Then make WORK (it must not exist before this step): `py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score', exist_ok=False)"`.

**S2. Hashes.** First, into WORK only (never printed, never into `_xfer`), from your own records:
- copy your own `rows_capture.py` (54b7d954, the copy your NEWPOOLS_FULL and CDFRESH_N41_STAGE work used), bytes unchanged, to `WORK\rows_capture.py`;
- `WORK\KEYS_N41.json`: a JSON list of your own key paths of the 14 documents of SET14 (your sealed pool), one a document;
- `WORK\BUNDLE_TO_ID.json`: `{bundle: {"item_id", "document_id"}}` for `cd_fresh_60_41` to `cd_fresh_60_54`, copied from your CDFRESH_DRAW records;
- `WORK\TIERS_N41.json`: `{item id: tier (0, 1 or 2, an integer)}` for the 14, from your CDFRESH_DRAW records.
Print only the counts (14, 14, 14). Then, once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_checks.py <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\B\code_cdn41_score <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged
```

It checks SCORE_WT against section 8's table (31 files, the afe646b6 blobs; a file equal only in LF form is
counted and said), the BSCORE pair, the six scripts, every file of MANIFEST.json (0 missing, 0 unlisted, 0
differing, 0 links), STAGED against its staged_digests.json (begins c85d60ed; 70 files, 0 differing expected) and
`WORK\rows_capture.py` (54b7d954...). Record every printed line; it must end `S2 checks clean`. `refused: ...`
(exit 2) is a STOP. Also report the SHA-256 of SET14 (must be 3d04511a1fcf7c77213a6b41aafbd4d852aae7593fbf3986e0c39c890c93080e)
and of `IN\MANIFEST.json`. The cloud prompts file is checked in S7 by the runner, before it is used.

**S3. Selection, then faults, from run metadata only (no reply).**

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_select.py <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\m1\light-20261203T092129-35ecbe91 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\m2\light-20261203T092316-35ecbe91 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\none <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\runs\none <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\SELECTED_RUNS.json
```

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_faults.py <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\SELECTED_RUNS.json <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\FAULTS_N41.json
```

Record both printed count lines, every `fault:` line, and both files' SHA-256. It checks, per used run,
`machine.instance_type` gpu_1x_a10, `commit` and the `plan.json` commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1,
`remote_exit` present; it counts `timing.stopped_at_deadline` and non-zero exits. Any fault gives S9
`--not-a-reading "<fault text>"`. Also report, from each `light_run_summary.json`, `machine.instance_type`,
`remote_exit`, `commit` and `timing.stopped_at_deadline`, and from each `plan.json` its `commit` (fields only).

**S4. Fixture proofs**, once each, from SCORE_WT, last line of each reported; a failed check is a STOP:
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\newpools_read_checks.py` (129 clean expected)
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_fresh_paired_checks.py` (46 checks)
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_fresh_classes_checks.py` (26 checks)
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\budgeted_score_checks.py`
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_split_counts_checks.py` (17 clean, 4 neutralisations fail)
- `py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_cloud_rows_capture_checks.py <USER_HOME>\local\shimmer-roles\B\code_cdn41_score` (18 clean, 3 neutralisations fail)

**S5. Inputs (WORK only), one command:**

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_inputs.py <USER_HOME>\local\shimmer-roles\B\code_cdn41_score <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\staged <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\SELECTED_RUNS.json <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\BUNDLE_TO_ID.json <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\KEYS_N41.json <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\TIERS_N41.json
```

It writes `B3_RUNS_N41.json`, `B3_RUN_DIRS\<document id>\` for all 14, `doc_text_n41\`, `PLAN_N41.json`,
`GOLD_N41.json`, `CLASSES_N41.json` and `NOT_SURE_FORMS.json`, and prints one count line (record it; class counts
13 and 1 expected). It never stops for a missing run; it stops only when the set file, the bundle map and the 14
bundles disagree, or a set item gets no gold or two (a STOP). Report the SHA-256 of PLAN_N41.json and GOLD_N41.json.

**S6. The local reading** (k = 1; newpools_read.py reading np_cd_n41_14 through quote_read and fallback_read_v2), once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\rows_capture.py <USER_HOME>\local\shimmer-roles\B\code_cdn41_score fallback_read_v2 np_cd_n41_14 <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_LOCAL.jsonl newpools quote read --plan <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\PLAN_N41.json --k 1 --out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41_QUOTE_REPORT.json
```

Record every printed line (counts and figures only), the (d) arm's kept and taken counts as quote_read prints them,
rows_capture's count line (rows by arm and reason), the k1 line's time and set_sha256 (must be SET14's 3d04511a...),
the exit code, and the report's and rows file's SHA-256 and size. A non-zero exit or a refusal: record it and the
lines before it, do not run it again; the local arms are then absent (missing-arm rule, S7b) and S9 gets
`--not-a-reading "<refusal>"`.

**S7. The cloud reading** (k = 1), once, through the pinned runner (D-1271: it checks cd_cloud_rows_capture.py
0690af2b and the prompts file 0d92661c, reads the key paths from `WORK\KEYS_N41.json`, and runs the prereg's S7 command
`cd_cloud_rows_capture.py <SCORE_WT> <WORK>\ROWS_N41_CLOUD.jsonl e_cloud cloud --reading np_cd_n41_14 --set-file
<SET14> --keys <KEYS> --cloud-prompts <IN>\cloud\b1_prompts.json --cloud-reason <CLOUD> --k 1 --out
<WORK>\N41_CLOUD_REPORT.json` in its own process, arguments unchanged):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_cloud_read.py <USER_HOME>\local\shimmer-roles\B\code_cdn41_score <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score
```

Record every printed line (the two MATCH lines, `keys 14`, the capture's count and gate lines, the k1 line's time and
set_sha256), the exit code, the SHA-256 and size of `N41_CLOUD_REPORT.json`, `ROWS_N41_CLOUD.jsonl` and
`ROWS_N41_CLOUD.jsonl.gate.json`, and the gate file's counts. `refused: ...` (exit 2, nothing run) or a non-zero exit
of the capture: record it, do not run it again; the cloud arm is then absent (missing-arm rule, S7b) and S9 gets
`--not-a-reading "<refusal>"`. CLOUDR does not exist (no cloud retry ran), so the prereg's `_r2` command and its
selection one-liner are not run, and `ROWS_N41_CLOUD.jsonl` is the cloud rows file in S7a, S9, S10 and S11.

**S7a. The no-reply lists**, from the rows files only, one per reported arm:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_missing.py <USER_HOME>\local\shimmer-roles\B\code_cdn41_score <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json
```

It writes `MISSING_A.txt`, `MISSING_D.txt`, `MISSING_B1.txt` and `MISSING_CLOUD.txt` (one comma-separated line
each, empty when none) and prints counts only; record them. Below, `<MISSING_D>`, `<MISSING_B1>` and
`<MISSING_CLOUD>` are the lines of those files, given as one argument each (`""` when empty). Read them only to pass
them on; never print them.

**S7b**, only for an arm with no rows (S6 or S7 refused): write its placeholder rows file exactly as prereg 8.1 S7b
says (`WORK\ROWS_N41_LOCAL_PH.jsonl`: 14 rows each of d_quote_fallback and b_b1, reason "missing", reading
np_cd_n41_14; or `WORK\ROWS_N41_CLOUD_PH.jsonl`: 14 rows of e_cloud, outcome F, benchmark np_cd_n41_14), each row
labelled "placeholder, arm absent: <reason>"; S9 and S10 take it in place of the absent file and that arm's missing
list is all 14 item ids. Not run when both readings wrote rows.

**S8. The no-space cut count and pair coverage.**

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_split_counts.py --runs <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\B3_RUN_DIRS --classes <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\CLASSES_N41.json --out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41_SPLIT_COUNTS.json
```

(no `--split`: the shipped stamp of afe646b6, equal to 35ecbe91's; an empty document folder counts as a document
with no pair rows.) Then:

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\coverage_n41')"
```

```
py -3.12 -X utf8 -c "import sys,json; from pathlib import Path; sys.path.insert(0, r'<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools'); import bscore_common as C; import score_untouched as S; C.load_code(r'<USER_HOME>\local\shimmer-roles\B\code_cdn41_score'); import gate_score as G; m=S.load_mods(); docs=sorted(set(G.set_items(r'<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json','contradoc')[1].values())); labels=[{'document_id': d, 'class': 'NONE', 'basis': 'silent'} for d in docs]; counts, code = S.coverage(m['coverage_check'], labels, Path(r'<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\B3_RUN_DIRS'), r'<USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\coverage_n41', 'n41', 0.95, m['contradoc_leaning']); print(len(docs), 'documents'); print(json.dumps(counts, sort_keys=True)); print('coverage exit', code)"
```

Record every printed line of both (counts only) and the output's SHA-256. The coverage line is a gate line, never in
place of a figure.

**S9. Paired comparisons**, once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_fresh_paired.py --reading np_cd_n41_14 --local <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_LOCAL.jsonl --cloud <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_CLOUD.jsonl --expect-n 14 --set-ids <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json --missing-d <MISSING_D> --missing-b1 <MISSING_B1> --missing-cloud <MISSING_CLOUD> --never-run-local "" --never-run-cloud "" --out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41_PAIRED.json
```

plus `--not-a-reading "<reason>"` only when S3 listed a fault or S6 or S7 refused. `--faults` is never given. Record
every printed line (the count line, the three comparison lines with difference, interval, discordant counts, McNemar
p and word, each "beside it" line, a "not a reading" line if printed), the exit code and the output's SHA-256.

**S10. Per-class figures**, once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\cd_fresh_classes.py --reading np_cd_n41_14 --local <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_LOCAL.jsonl --cloud <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_CLOUD.jsonl --set-ids <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json --expect-n 14 --gold <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\GOLD_N41.json --expect-counts 13,1 --not-sure-forms <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\NOT_SURE_FORMS.json --missing-d <MISSING_D> --missing-b1 <MISSING_B1> --missing-cloud <MISSING_CLOUD> --never-run-local "" --never-run-cloud "" --arms d_quote_fallback,b_b1 --out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41_CLASSES.json
```

Record every printed line (per arm counts, C, W, A, F per class, recall per class as "k of n", balanced accuracy,
accuracy, the floors 0.9286 and 0.0714, the floor line, the tier split, the not-sure line), the exit code and the
output's SHA-256.

**S11. Rule 21, the headline.**

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_n41_score\tools\n41_budgeted_rows.py <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score <USER_HOME>\local\shimmer-roles\B\code_cdn41_score <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\cloud\cd_fresh_60_n41_14\set_ids.json
```

then

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\B\code_cdn41_score\benchmark\baselines\budgeted_score.py score --rows <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\ROWS_N41_BUDGETED.jsonl --seed 20261203 --gold-upper-bound --batch-out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41.human_batch.jsonl --key-out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41.human_key.private.json --out <USER_HOME>\local\shimmer-roles\B\cdfresh_n41_score\N41_BUDGETED_REPORT.json
```

Record every printed line of both and the exit codes. If the batch has rows, copy the batch file (no key), blind, to
`<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\ESCALATION\BATCH_CDFRESH_N41.jsonl`; if that file exists
already, skip the copy and say so. An arm absent under the missing-arm rule keeps its arithmetic figures; its F rows
here give the same BA 0.

**S12. Hand-back** to OUT: counts, figures, digests, exit codes and the beside-every-figure lines only.
`OUT\CDN41_SCORE_RESULT.md`, in this order:
- S1 to S4 results; S3's lines and fields per run and both files' SHA-256; S5's count line and digests; the exact
  command lines of S3 and S5 to S11 (key paths are never on them; the `--missing-d`, `--missing-b1` and
  `--missing-cloud` values are written as the placeholders `<MISSING_D>`, `<MISSING_B1>`, `<MISSING_CLOUD>` with each
  list's item count beside them, never an item id); each exit code; each k1 line's time and
  set_sha256; every output's SHA-256 and size.
- One table, one row per arm ((d) quote-checked Shimmer "new Shimmer 35ecbe91", the headline; B1 "bare model at
  35ecbe91"; cloud reference by its model id as the report prints it; pipeline alone "new Shimmer 35ecbe91, B3
  without composition", beside, never the headline). Columns: budgeted accuracy BA at 5 percent (the headline, rule
  21), full-coverage accuracy (n 14, rule 20), N, C, W, A, F, coverage, selective accuracy, escalation rate, strict
  accuracy, effective reliability, F rate, positives detected (k of 13), per-class recall (positive k of 13, negative
  k of 1), balanced accuracy; for B3 also the documents with at least one kept pair, the pair decisions settled and
  unsettled (sums over the 14) and the pairs proposed against the cap of 60, where your outputs print them (else
  "not printed"). Rule 20: every arm gets a number; a refused or absent arm is written where its figure would stand,
  with the reason beside it.
- Above every table, the heading: "ContraDoc is a side measure, a no-harm check: Shimmer keeps the bare model's
  ability here (roughly equal is the expected and acceptable result); no main claim rests on it."
- Beside every figure (never in its place): a gate line with coverage, F counts and, among them, the never-started
  and no-reply counts with their reason ("counted F at N 14: never started" or "... no reply by the read time"),
  cap kills, late items, the tier split, the class counts and floors (13 positive, 1 negative; majority floor
  0.9286, minority floor 0.0714), the floor line for an arm at or below the majority floor as S10 printed it, the
  S8 coverage line and the no-space cut count by gold class (sum, median, documents with at least one) with the line
  "a possible trace of how the files were made; never a signal, no figure is adjusted by it", the version label,
  the gate line "single checks only at 35ecbe91 (840 to 844, 546, 809 to 816, 495 to 499; 325 its known red); check
  339 PASS 191 of 191 at the lead tip for the set entry; no full gate", and these sentences word for word:
  - "The not-sure forms differ: B1 and the cloud offer the same option (06be3f2d), B3 offers none, so abstention and
    budgeted accuracy are not like for like between B3 (and (d)) and the other arms."
  - "The negative class is one document: its figure is that document's outcome, never a rate."
  - "No figure here is compared with a figure of another Shimmer version (plain Shimmer e9cccd28 or quote-checked
    Shimmer at an earlier commit), in a table, a sentence or a difference (D-1243, D-1281)."
  - "measured on development records before fixes (2) and (3)" (beside the passage_pair value 0.95).
  - "Fixes (2), (3) and (6) and their values were chosen after reading the errors on the 20 near-copy documents
    (cd_fresh_60_01 to _20), so those 20 are design data; they are not in this run and no figure here is compared
    with them."
  - "never read by any arm, but from the same ContraDoc source groups as read documents (tier 1) or flagged
    near-copies of them (tier 2): not a held-out claim"
  - alpha line: "alpha: ContraDoc 0.875, 7 of 8 items, Wilson 95 percent [0.529, 0.978], plain Shimmer, alpha, other
    documents" (a bar line only; no difference is computed or worded against it).
- Under the table: the three comparison lines of S9 with their words; beside each: "At this N a shown difference
  means one arm is far below always answering the majority label; "no difference shown" does not mean equal."; the
  line "The three comparisons are one family, each read at 0.05, uncorrected for the three; each is per document on
  C against not C (full-coverage correctness)."; beside the (d) figure: "Selected on these test sets, after their
  results were seen; it is at the bare model's level, not shown above it, and part of its answers are the bare
  model's." with the kept and taken counts of S6; "No plain Shimmer run (rule 22)."
- The escalation batch's row count and SHA-256 (or "no rows").
Then `OUT\DONE.json`, written last: `{"status": "DONE" or "STOPPED", "stopped_at_step": null or "S<n>", "faults": N,
"exit_code_select": N, "exit_code_faults": N, "exit_code_inputs": N, "exit_code_local_read": N,
"exit_code_cloud_read": N, "exit_code_missing": N, "exit_code_split_counts": N, "exit_code_coverage": N,
"exit_code_paired": N, "exit_code_classes": N, "exit_code_budgeted_rows": N, "exit_code_budgeted": N,
"result_sha256": "<SHA-256 of CDN41_SCORE_RESULT.md>"}`. Copy no report JSON, rows file, plan, run map, gold or tier
map, key, missing list, faults or selection file, or any id into `_xfer`.

**STOP.** Do nothing further. Never: open an answer key except through the pinned readers named here and n41_inputs.py
(gold map); print or copy a reply, prompt, document text, label, gold, per-document outcome or id; re-run any scoring
command, any light run, any cloud call or any machine; read anything of `cd_fresh_60_01` to `_40` or `_55` to `_60`;
edit or delete any input. The look counter of reading `np_cd_n41_14` is 1 after this request (the local and cloud
reads are the one look of the read time). Say nothing stronger than the interval allows: no "passed", "met" or
"beaten".

---

## Notes for the lead (not part of what role B reads; cut at this heading when placing)

- Place at or after the read time (prereg section 6: T0 + 170 minutes, about 12:12 by D-1287; both machines and the
  cloud run are back, so nothing is copied "as it stands"). Placing script:
  `py -3.12 -X utf8 <scratchpad>\cdn41score\place_cdn41_score.py` (`--dry-run` first). It refuses before the read time
  given with `--read-time`, copies with exclusive create, refuses any link or junction on a source or destination
  path, checks every copy by SHA-256 against its source, fills `written` and `answer_by` (+60 minutes) from the clock,
  cuts these notes, and writes MANIFEST.json last. It also writes the start file
  `docs/loop/private/role_starts/start_b_cdn41_score.cmd` (CRLF). Then: ALLOWED_STARTS.json, role_start_check PASS,
  tools/loop/role_starter.py (at most two role starts at once); DECISIONS line with the request's and MANIFEST's
  SHA-256.
- Bundle: built 3 Dec by the helper, `git branch xfer/cdn41-score-afe646b6 afe646b6` then `git bundle create
  shimmer_cdn41_score.bundle xfer/cdn41-score-afe646b6 ^31c856c3`, `git bundle verify` okay (one ref, requires
  31c856c3), 16,018 bytes, 4d892b77...; not pushed. Role B's lead_31c856c3.bundle does not hold afe646b6 (3 commits
  after it).
- Conflicts and choices, for the lead to accept or change:
  1. IN folder: the prereg's 8.1 names `<IN>` = `_xfer\lead_to_B\cdfresh_n41_score\`; the brief said
     `cdn41_score`. The prereg's path is used (one constant `X` in the place script if the lead prefers the other).
  2. D-1271: S7 names the cloud prompts file, so it runs through the pinned runner n41_cloud_read.py (arguments
     unchanged, keys from WORK\KEYS_N41.json as the prereg defines them). S2 is one pinned script n41_checks.py so no
     command names the prompts file or the staged replay prompts. Both are additions beside the prereg's five
     scripts, not changes of them.
  3. BSCORE: the lead cannot see whether role B holds the pair, so the pair is always copied into `<IN>\tools\`
     (the prereg's fallback) and BSCORE is that folder.
  4. staged_digests.json is checked by its prefix c85d60ed (the full hex is in role B's hand-back, which the helper
     did not open).
  5. The prompts file `cloud\b1_prompts.json` is copied from role B's own CDFRESH_N41_STAGE hand-back (the file
     the cloud run used, prompts_sha256 0d92661c...); the place script reads it only at placing, never in dry run.
  6. S4's last-line counts are the prereg's (section 8, D-1282 lines); the checks were not run by the helper.
