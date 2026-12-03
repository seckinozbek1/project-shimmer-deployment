# REQUEST_ROLE_B_ADAPTER_LINES

id: REQ-ADAPTER-LINES-20261202
written: 2026-12-02 11:27 +0300
answer_by: 2026-12-02 12:15 +0300 (the result; the first line of ACK within 15 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\ADAPTER_LINES\ACK-REQ-ADAPTER-LINES-20261202.md` (one line: "taken" and the time from your own clock) before step 1.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. `<USER_HOME>\local\shimmer-roles\B\code_gate` is inside your own folder and `_xfer\lead_to_B\newpools_after` is an added directory, so single commands on them are allowed. To compute a SHA-256 use `certutil -hashfile <absolute path> SHA256` or one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\NEWPOOLS_AFTER\BLOCKED.md` and stop.

For this request the added directory is `_xfer\lead_to_B\adapter_lines` (named XFER below) and a refusal goes to `_xfer\B_to_lead_dev\ADAPTER_LINES\BLOCKED.md`.

Written by a lead helper on 2 Dec 2026, modelled on REQUEST_ROLE_B_NEWPOOLS_AFTER. Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each command as written, one at a time, from the absolute path given. Each scoring command is run once. Do not print or open any reply, label, gold row or per-item text. Your answer carries counts, figures and digests only; copy every hash from this request character by character.

Purpose: ADAPTER_IN_SHIMMER_PREREG_20261202 (pre-registration draft of the adapter step 1 measurement, development data only) leaves two lines for you, to be filled before its launch:

- (A) the plain Shimmer line on the 218 headline SEM-TAB statements (47 tables, 23 articles) of the adapter development slice, with its interval, computed by script from the already recorded plain Shimmer run (b3_read_v2: labels by tools/adapter_lora/b3_read.py from the light runs shimmer_b3_g0 to g3 at e9cccd28; its score file b3_read_v2_score.json);
- (B) the SEM-TAB alpha line (rule 19 of RULES_20261201): the alpha figure on SEM-TAB-FACTS with its interval, from the alpha records you hold, or the words "no alpha SEM-TAB figure exists".

Nothing else. The development slice's labels are public development labels (eval.jsonl of the adapter track), not a key folder; no held-out set is read.

XFER is `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines`. WORK is a new empty folder of your own, `<USER_HOME>\local\shimmer-roles\B\adapter_lines_work` (make it; if it exists already and is not empty, STOP).

## Lead steps before sending (the lead does these; you do not)

L1. Placed in `XFER\inputs\`, bytes unchanged from the lead's records (DONE 2026-12-02 11:27 +0300): `score_dev.py` and `headline_rows.py` (tools/adapter_lora at commit 9185dfe00f24f4f51a4296ef737a491d5900a599; score_dev.py unchanged since commit ad4909c25663927f7b6d3d27e17718c1ff2b248d), `eval.jsonl` (data_v2 of the adapter track, the SHA-256 named in its manifest.json), `b3_replies.jsonl` and `b3_read_v2_score.json` (the recorded plain Shimmer labels and score), `index.json` (shimmer_staged_v2), `step1_items.json` (the 47 headline items). No git bundle: both scripts are standard library only and are checked by SHA-256.
L2. `XFER\MANIFEST.json`, SHA-256 d192ad0223aed5202d7c6934a154799d5d436d7471bf34888e091a3b6b77eba4, 990 bytes (written last).
L3. The lead never reads anything under `_xfer\lead_to_B` back.

## Steps

1. Inputs (any difference: STOP, no figure). `certutil -hashfile` each file and compare with this list (SHA-256, bytes):
   - `XFER\MANIFEST.json` d192ad0223aed5202d7c6934a154799d5d436d7471bf34888e091a3b6b77eba4 (990)
   - `XFER\inputs\score_dev.py` ce70912cf93ca043fd6fb241e01b5c22a74736a0b537a58adf8a9711e9d27b11 (6736)
   - `XFER\inputs\headline_rows.py` 29bc49386a2b5f9d3cfe54c8b4499fd72519fba4ad2dc8c2fc752539992ec126 (4082)
   - `XFER\inputs\eval.jsonl` ad3113cbc144aaa92c6899fc94e701624ff137875fc0eede4667e2f92a96e68d (1204960)
   - `XFER\inputs\b3_replies.jsonl` d0936ab25b7be62b23301cd36bf630a5209184fef6016fc0133296ba0faaf075 (17803)
   - `XFER\inputs\b3_read_v2_score.json` 2a44467025cb80b084893f0ac5e1139dcb8c1c4dac52e69c83cf44fb719d923f (69218)
   - `XFER\inputs\index.json` f82a6ed64004fae00ccd0acdc14b4087a31f4eeb916202bb7789c205c90602c1 (7044)
   - `XFER\inputs\step1_items.json` 883afbc7a52d22600ec5a58b66532894b83f075528e9da506a20231e78fa2012 (1869)
   Sizes: read them with `py -3.12 -c` printing `os.path.getsize` of each path (one call), or from `dir` of the folder.
2. Make WORK (`mkdir <USER_HOME>\local\shimmer-roles\B\adapter_lines_work`).
3. Line (A). Run once, with KMP_DUPLICATE_LIB_OK=TRUE (set by the start file):

```
py -3.12 -I -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\headline_rows.py --eval <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\eval.jsonl --index <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\index.json --items <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\step1_items.json --out <USER_HOME>\local\shimmer-roles\B\adapter_lines_work\eval_218.jsonl --replies <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\b3_replies.jsonl --score-out <USER_HOME>\local\shimmer-roles\B\adapter_lines_work\PLAIN_218_SCORE.json --reference <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\adapter_lines\inputs\b3_read_v2_score.json
```

   What it does: it first scores the whole slice (266 rows) from the recorded labels and must reproduce b3_read_v2_score.json's summary and intervals exactly (it prints `reference_reproduced`; false means exit 3 and no figure: record it and STOP). It then keeps the SEM-TAB rows of the 47 tables of step1_items.json (expected: rows 218, tables 47, articles 23; any other count: record it and STOP), writes them to WORK, and scores them with score_dev (full coverage: an abstention, an unreadable or a missing answer counts wrong; interval by score_dev's own bootstrap, cluster = table document, 2000 draws, seed 20261109). It prints counts and figures only. Expected from the lead's records for the point figure: accuracy 0.7936 (173 of 218); a different figure is reported as printed, not corrected.
   Exit code other than 0: record it and the lines printed, do not run again, STOP.
4. Line (B). From your own alpha records only (the alpha release's scoring records you hold; `_xfer\B_to_lead_dev\BSCORE\UNTOUCHED_RESULT.json` holds the sets `contradoc` and `scitab` only, the source of the ContraDoc 0.875 and SciTab 0.846 and 0.733 alpha lines): find whether any alpha figure on SEM-TAB-FACTS exists (a scored set of SEM-TAB-FACTS tables read by the alpha Shimmer). Search file names and JSON keys by script, never print a label or a text. If one exists, report: the file (path and SHA-256), the set name and size (statements, tables), the measure (two-class macro-F1 or accuracy, full coverage or answered), the figure and its interval as recorded, and whether its label set is two-class (supports, refutes) or three-class. If none exists, write exactly: "no alpha SEM-TAB figure exists", and list the records you searched (paths only).
5. Hand back. Write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\ADAPTER_LINES\ADAPTER_LINES_RESULT.md`: step 1's digests as checked (pass or the difference), the exact command line of step 3, its exit code and every line it printed (they are counts and figures only), the SHA-256 and size of `PLAIN_218_SCORE.json` and of `eval_218.jsonl` (the files stay in WORK; do not copy them), line (A) as one row "SEM-TAB accuracy, plain Shimmer, 218 headline statements: <accuracy> (<correct> of 218) [<low>, <high>]; macro-F1 <figure> [<low>, <high>]; coverage <figure>; table clusters 47, articles 23", and line (B) as in step 4. Then `ADAPTER_LINES_DONE.json` beside it: `{"status": "DONE", "exit_code_line_a": N, "alpha_semtab_found": true or false, "result_sha256": "<SHA-256 of ADAPTER_LINES_RESULT.md>"}`.

STOP. Report only: result, the exit code, the step you stopped at if any, and the figures printed. Nothing else. The sample is small (218 statements in 47 tables, 23 articles) and development data seen in selection; say so beside the figures. Say nothing stronger than the interval allows: no "passed", "met" or "beaten".

## Notes for the lead (not part of what role B reads)

- No git bundle: headline_rows.py and score_dev.py are standard library only; role B checks them by SHA-256 against the committed blobs (autocrlf false, LF bytes).
- headline_rows.py's interval is score_dev's (cluster = table, seed 20261109), the same method as the recorded 247-statement line [0.7375, 0.8377]. The pre-registration's paired difference by article (seed 20261202) is a separate computation, still to be scripted and pinned before the launch (prereg section 5, OPEN).
- Start file: docs/loop/private/role_starts/start_b_adapter_lines.cmd (add to ALLOWED_STARTS.json). Placing: the live copy (notes removed) is `_xfer\lead_to_B\adapter_lines\REQUEST_ROLE_B_ADAPTER_LINES.md`.
