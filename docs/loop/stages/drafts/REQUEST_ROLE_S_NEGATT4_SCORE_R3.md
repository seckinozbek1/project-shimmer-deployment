# REQUEST_ROLE_S_NEGATT4_SCORE_R3 (lead, 2 Dec 2026; negotiation attempt 4 scoring at the read time; prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md FINAL at 14b20fd8, file SHA-256 3694741ecaaa980bd0c1387f790d356e9c230d4dc0cb16186cadd0d2ebfc6cfa (D-1221), B5, B6, B7, B8, B9, B12; RULES_20261201.md rules 13, 15, 19, 20, 21; D-1226, D-1227, D-1229)

R3 (lead helper, 2026-12-03 01:47 +0300): this copy supersedes R2, whose Part B refused at nat4_rows.py:286 "an at_allowance id is outside the set" because neg_advisor's measurement rows carry no item_id, so the at_allowance ids came out null (D-1274); R2 had replaced the first run after its v1 answers schema stop (D-1263); no figure was read from either run. Every working and hand-back folder and file here carries the R3 suffix; the first run's and R2's folders stay as they are, never read, reused or deleted.

DRAFT, not placed, written 2026-12-02 21:04 +0300 by a lead helper. Nothing here is placed, copied, started or run.
No reply text, answer key or role folder content was read to write it; only the lead's own run folders (names,
sizes, plan digests, exit codes), the lead's staged_digests.json and the _xfer hand-back files.

This file holds two role S requests, placed one after the other, each cut out by the place script at its
`=== CUT` line, stamped and written to `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\` under its own name:

- Part A, `REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md`: check the copy, read the replies into answers files, count the
  at-allowance replies, write the nat4 manifest (the fetch snapshot), hand back its SHA-256. No figure.
- Part B, `REQUEST_ROLE_S_NEGATT4_SCORE_B_R3.md`: placed only after the lead has written the manifest's SHA-256 and the
  fetch time in DECISIONS.md (prereg B7 item 1: "the fetch snapshot's digest written to DECISIONS.md with the fetch
  time before scoring"). Reading check first, then the prereg's scoring, then the hand-back.

Why two parts: nat4_rows.py holds the manifest to `--expect-manifest-sha256`, and the prereg wants that digest in
DECISIONS.md before scoring. The manifest is role S's (its answers files and at-allowance lists can only be made on
role S's side), so its digest exists only after Part A. One session cannot both make it and have the lead record it
first.

## Lead notes (not part of either request)

### Facts at drafting time (counts, digests and timings only)

- Read time R = 2026-12-02 23:26 +0300 (D-1229: h08 relaunched 19:55, R = its launch plus 211 minutes). All ten
  chunks ended remote_exit 0, termination confirmed (DECISIONS 20:08 and 20:38). Late line expected empty: every
  chunk was back before R, so `not_finished_at_snapshot` should be 0; if not, those items go on a later `--line late`
  request (rule 13).
- Smoke go: go for B1, QS, QSR and cloud (D-1226), smoke_go.json
  b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030, in role S's
  `_xfer\S_to_lead\NEGATT4\SMOKE_GO\`.
- Cloud headline (D-1227): S_NAT4_CLOUD_HEADLINE.json says "answered 40 of 40, spent 2.2839 USD, at allowance 0,
  complete"; hand-back NAT4_CLOUD_HEADLINE_HANDBACK.json f9291da2a3dce5be686a7133168783766063604d7c37ef5a4d68173cd73fec94,
  texts_folder run_20261202_191920, texts_sha256 0331744017568f75a069402877eff9015bf6e1cf28da02b668e9854369705c49,
  stop_reasons_sha256 87a443cdd51ca5fdfa4d0b510bc7f63184a9c81acb2b9d5afcbc03149610a2d8, prompts a31fafde... No cloud
  item was cut, so `--cloud-cut none` (B7 item 9, B10). The lead writes "cloud cut: none (40 of 40, D-1227)" in the
  DECISIONS line of placing step 4.
- Chunk run folders (output\light_runs\NEGATT4\, run_id from each hNN.log; the refused h08 folder
  light-20261202T192118-87541262 has no plan.json and no results and is NOT copied):

| chunk | run folder | results files | results bytes | plan.json SHA-256 | light_run_summary.json SHA-256 | QS prompts | QSR prompts |
|---|---|---|---|---|---|---|---|
| h01 | light-20261202T191836-87541262 | 83 | 387,850 | 4eb17fda4ee50c9aea95141f9146485e09e93440150fda56bff4e381c4601b29 | 875d30730905fcdb5c67b19d7e52a006414f756f28cdabf786d45a20ec84031e | c49cf050 | 1adec217 |
| h02 | light-20261202T191844-87541262 | 67 | 310,819 | 30b7339018b591be9e3fdb1b84b22e2e64261023d393f47f4a0a93294b516ae0 | 96ff735af917b83f3a718cebf88bde87d247294f1b73be76340228ec668a4a04 | c635416f | 4b7c1c31 |
| h03 | light-20261202T191852-87541262 | 85 | 419,078 | e96a06e87ce036741cefbe63731e892340826106be9620b527265816629cb950 | 577cee71359f1a577919dd5a379dbb3d30daa7a72e143816e93a070283af85eb | 072ccf98 | dcb9ceb5 |
| h04 | light-20261202T191954-87541262 | 73 | 424,558 | c9a71a561addcac7b6af3fcb126d4f30855c4bf2a29ac541d28a725fedd755d2 | c1b53061227e666fb39d4504ce4907ea115b38212db9f2e585c50fd02d4379aa | 7b47adc9 | 9a7a9de3 |
| h05 | light-20261202T192001-87541262 | 107 | 522,077 | 355f2d35fd1cb534e956ebafac9b0789c2eebb1bea257c9b9059ae4df7d8fb96 | c65006a7ae29a2ab4ca66802c0c0b932ed9a22b849be98039daf9e3d34a2b2b4 | 6a1fdff1 | 91a18081 |
| h06 | light-20261202T192009-87541262 | 83 | 381,641 | f5ac8f8c6ee75611af0d3762fab80a082a695d1d520d611d62db65137fa74c38 | 94fe8df242351fd5287ac9508f1456dda02dd11c608a08eb7451ea870cc90e01 | ab05675d | a860c7a4 |
| h07 | light-20261202T192110-87541262 | 79 | 353,608 | e79e229548ea7b6080fb6f9b6b63263a174204b2e8225eeb1bb11324d940cff6 | 49cb527079f4f6f3e788b1909dc73887c65e73afc8ab6fd3c20bf21de18d5c12 | 873601ed | 66720393 |
| h08 | light-20261202T195556-87541262 | 91 | 457,293 | 4dd80707a20a5cc1a83797b10c5e7cc2cece4633a93bf089708853d6688aa0a6 | 4ef039f0c0137cfa4e9dafba3e6ee7ca96ad959e79109fa2b11f8a8f85a5d4b9 | 02c394d8 | 83f82868 |
| h09 | light-20261202T192126-87541262 | 79 | 400,577 | 9db6d190b3050f856d563d298bab6c3c02362236f636aace94ead2e98a2d80bb | 69fa74382f0118827c228b13aeedba903c98563c0d65b119e5c1c7d1857d3696 | 5518f450 | 17f8d4a7 |
| h10 | light-20261202T192227-87541262 | 77 | 377,493 | dcf13634efe8743c545377a7051bb07edd86bdf9529ecec3f29288b2bf1d5a1e | 2649ea58daaf2bb5e21d2d18be09c61f918d1257a3bf7d708929279ed1cacf58 | fa2062d8 | eadde270 |

  The QS and QSR prompts digests (first 8 hex here; full values in external\s05\NEG_ATT4_LIGHT\staged\staged_digests.json
  f3ba0cad and in role S's NAT4_HANDBACK.json dc370ad0) equal each plan.json's `replay.prompts_sha256`. The pass folder
  inside a chunk's results is `evidence\hNN_qs\B1\b1\nval40` and `evidence\hNN_qsr\B1\b1\nval40` (replay_measurement.json
  and audit\model_replies), as for the smoke (nat4_smoke_spec.py PASS).
- Smoke line (prereg B3 item 2, B6 items 2 and 3, rule 20): the smoke's 4 v2dev_1 items are scored on their own line,
  never in the headline. Role S already holds the unpacked smoke results and its answers files
  (S\NEG_ATT4\smoke_go\work\, from NAT4_SMOKE_GO); Part A makes the smoke manifest from them, Part B scores it.

### OPEN before placing (blockers)

1. `nat4_manifest.py` does not exist yet. Nothing in external\s05\NEG_ATT4_LIGHT writes a `nat4-manifest-v1` file
   (only nat4_rows.py reads one and test_nat4_rows.py builds fixtures). Writing it by hand with the Write tool (20
   answers paths and digests, 20 at-allowance lists of ids, the cloud block) is not safe for a Sonnet session at low
   effort. A lead helper is needed, with a fixture proof, before Part A is placed. What it must do, Python and the
   tokenizer only, prints counts and digests only, never an id or a text, exit 0 written, 2 refused (nothing written):
   - `--copy DIR --expect-copy-manifest-sha256 H`: COPY_MANIFEST.json at H; every listed file at its size and SHA-256;
     no extra file in DIR\runs;
   - per chunk h01 to h10: plan.json's two item ids are hNN_qs and hNN_qsr with `replay.prompts_sha256` equal to the
     hand-back's NAT4_hNN_qs_prompts.json and NAT4_hNN_qsr_prompts.json digests (read from NAT4_HANDBACK.json, held to
     dc370ad0...); each pass folder's replay_measurement.json has that prompts_sha256 and `complete` true, else that
     part's answers are null in the manifest (rule 20: a partial or absent part never stops the run; a complete false
     pass is still read, its missing items scored as missing);
   - runs the bound checkout's `benchmark\baselines\neg_advisor.py answers --prompts P --run PASS --out F` per pass
     (as nat4_smoke_spec.py does), and `nat4_rows.py at-allowance --code WT --prompts P --pass PASS --out IDS` per
     pass (b1 and system_advice groups from the qs pass, system_advice from the qsr pass);
   - cloud: `neg_advisor.py texts --prompts NAT4_cloud_prompts.json --texts <work-root>\headline\run_20261202_191920\texts.json`
     with texts.json held to the hand-back's texts_sha256, and `nat4_rows.py cloud-at-allowance` on stop_reasons.json
     held to stop_reasons_sha256;
   - writes MANIFEST.json in the nat4_rows.py docstring form (chunk names h01 to h10; b1 block = the qs answers file
     with the qs prompts digest; at_allowance b1 from the qs pass's b1 group, qs from its system_advice group, qsr from
     the qsr pass's system_advice group), and with `--smoke` the same for the smoke into SMOKE_MANIFEST.json from role
     S's existing smoke work folder (answers_qs.json, answers_qsr.json, answers_cloud.json and the unpacked pass
     folders, each held to the digests S_NAT4_SMOKE_GO.json and the smoke spec recorded), with
     at-allowance run on the smoke passes and on the cloud smoke's stop_reasons.json;
   - last line: `NAT4 manifest written: chunks 10 (answers present b1 <n> qs <n> qsr <n>), cloud 1, at-allowance b1 <n>
     qs <n> qsr <n> cloud <n>; manifest <sha256>; smoke manifest <sha256>`.
   Its SHA-256 and its test go into Part A at placing (TO_FILL_NAT4_MANIFEST_SHA256).
2. The place script `place_nat4_score_r3.py` (the pattern of place_nat4_smoke_go.py and place_nat4_cloud.py, in the
   lead's scratchpad): `--part A|B`, `--dry-run` first. For A: makes `lead_to_S\gen\NAT4_SCORE_R3` with exclusive create;
   copies, per chunk, only `light_run_summary.json`, `plan.json` and the whole `results\` folder of the run folder in
   the table above into `gen\NAT4_SCORE_R3\runs\hNN\` (SHA-256 before and after for every file, refused on a link or a
   junction anywhere in the source or target); writes `gen\NAT4_SCORE_R3\COPY_MANIFEST.json` (schema nat4-copy-v1: per
   chunk the run_id, then per file the path relative to `runs\`, size in bytes and SHA-256; the copy start and end
   times from the clock; nothing else); copies the tools below into `gen\NAT4_SCORE_R3\tools\`; cuts Part A out of this
   file, fills every TO_FILL, stamps written and answer_by from the clock (answer_by = written plus 60 minutes),
   refuses if any TO_FILL is left, writes `lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md`. For B: only after the DECISIONS
   line of step 7 exists (it takes the manifest SHA-256 and the line's decision id as arguments and checks them against
   S_NAT4_SCORE_A_R3.json); cuts Part B, fills, stamps, refuses a TO_FILL left. Proof on a temporary folder before use.
3. The tools copied into `gen\NAT4_SCORE_R3\tools\`, each held to the digest after the arrow:
   nat4_rows.py -> 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1 (B12 item 6);
   nat2_score.py (from external\s05\NEG_ATT2_LIGHT, must sit beside nat4_rows.py) -> 7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d;
   nat4_budgeted_rows.py -> 4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88;
   budgeted_score.py (`git show 87541262:benchmark/baselines/budgeted_score.py`, must sit beside nat4_budgeted_rows.py) -> a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34;
   NEGATT4_BAR.json (external\s05\NEG_ATT4_LIGHT\bar) -> f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a;
   nat4_manifest.py -> 0fbe50a76a27a9dac9da8122e47c2e09c7b925d4a6057df0776cbf6eb7e61f76 (fixed after D-1274; test_nat4_manifest.py c76e3b70ec8372d9119560a6738b9200da7291b404a26ec0e119170967563304).

### Lead steps to place (in order; every time from Get-Date in the same command)

1. Before R: blockers 1 to 3 closed; nat4_manifest.py and place_nat4_score_r3.py with their proofs PASS; commit them.
   Recheck `git -C <USER_HOME>\local\shimmer-deployment\.claude\worktrees\negatt4-form rev-parse HEAD` is 87541262
   and the pins of section 3 above.
2. At R (23:26, not before; prereg B7 item 1: no count of any attempt 4 reply is opened before the request is placed):
   `py -3.12 -X utf8 <scratchpad>\place_nat4_score_r3.py --part A --dry-run`, then without `--dry-run`. It prints the copy
   start and end times, the number of files and bytes per chunk (must equal the table above) and COPY_MANIFEST.json's
   SHA-256.
3. Add `start_s_negatt4_score_a_r3.cmd` (below, CRLF) to `docs\loop\private\role_starts\`, add its name to
   `docs\loop\private\role_starts\ALLOWED_STARTS.json` (a list of file names), run
   `py -3.12 -X utf8 tools\loop\role_start_check.py` on the real file (PASS), start it through
   `tools\loop\role_starter.py`.
4. DECISIONS.md line (Launch, "attempt 4 scoring part A"): fetch time = the copy's start and end times, COPY_MANIFEST
   SHA-256, file and byte counts per chunk, request SHA-256, "cloud cut: none (40 of 40, D-1227)", "read time met
   (all ten chunks back before 23:26)".
5. Wait with inbox_wait.py; read only S_NAT4_SCORE_A_R3.json and NAT4_SCORE_A_R3_DONE.json (counts and digests).
6. If Part A stopped: one fix, then a new Part A under a new folder name (never overwrite).
7. DECISIONS.md line (Result, "attempt 4 fetch snapshot"): MANIFEST.json SHA-256 and SMOKE_MANIFEST.json SHA-256 from
   the hand-back, the fetch time of step 4, under a decision id. This is the digest prereg B7 item 1 names.
8. `place_nat4_score_r3.py --part B --manifest-sha256 <step 7> --smoke-manifest-sha256 <step 7> --decision D-<n>`
   (dry run first), allow-list and check `start_s_negatt4_score_b_r3.cmd`, start it.
9. After Part B: read S_NAT4_SCORE_R3.json, NAT4_SCORE_R3_DONE.json and RESULT_NEGATT4_SCORE_R3.md (figures and counts only,
   no id). Copy PANEL_BATCH.jsonl's rows into `docs\loop\private\ESCALATION_QUEUE.md` for Seckin as one blind batch,
   plain Turkish, one line per row (rule 21; no AI panel answers attempt 4's queue, B7 item 5). DECISIONS Result line
   with every figure and its gate lines; FOR_SECKIN entry in Turkish (rule 23); issue sweep.

### Start file drafts (CRLF line ends; each line its own command; role_start_check on the real file)

Part A, `docs\loop\private\role_starts\start_s_negatt4_score_a_r3.cmd`:

```
@echo off
rem Role S session NEGATT4_SCORE_A_R3 (lead 2 Dec 2026, unpaid; NEG_DEV_ATTEMPT4_PREREG.md B7 item 1, B9; D-1221, D-1229): role S checks its bound copy S\trees\NEGATT4\wt at 87541262, checks the copied chunk run folders against COPY_MANIFEST.json, reads the replies into answers files, counts at-allowance replies, and writes the nat4 manifest (the fetch snapshot) and the smoke manifest. No API call, no key, no model (tokenizer only). Sonnet, effort low, same flags as start_s_nat4_smoke_go.cmd. Placed by place_nat4_score_r3.py --part A.
set CLAUDE_CODE_EFFORT_LEVEL=low
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set PYTHONDONTWRITEBYTECODE=1
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
cd /d <USER_HOME>\local\shimmer-roles\S
if not exist ..\_xfer\lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md (echo REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md missing: stop & exit /b 2)
findstr /c:"TO_FILL" ..\_xfer\lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md >nul && (echo the request still holds TO_FILL: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\gen\NAT4_SCORE_R3\COPY_MANIFEST.json (echo NAT4_SCORE_R3 COPY_MANIFEST.json missing: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_manifest.py (echo NAT4_SCORE_R3 nat4_manifest.py missing: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py (echo NAT4_SCORE_R3 nat4_rows.py missing: stop & exit /b 2)
if not exist ..\_xfer\lead_to_S\gen\NAT4_SCORE_R3\runs\h10\plan.json (echo NAT4_SCORE_R3 runs\h10 missing: stop & exit /b 2)
if not exist trees\NEGATT4\wt (echo trees\NEGATT4\wt missing: stop & exit /b 2)
if not exist NEG_ATT4\smoke_go\work (echo NEG_ATT4\smoke_go\work missing: stop & exit /b 2)
if not exist ..\_xfer\S_to_lead\NEGATT4\CLOUD_HEADLINE\NAT4_CLOUD_HEADLINE_DONE.json (echo NAT4_CLOUD_HEADLINE_DONE.json missing: stop & exit /b 2)
if exist NEG_ATT4\score_r3 (echo S\NEG_ATT4\score_r3 exists already: stop & exit /b 2)
if exist ..\_xfer\S_to_lead\NEGATT4\SCORE_A_R3 (echo S_to_lead\NEGATT4\SCORE_A_R3 exists already: stop & exit /b 2)
echo start %DATE% %TIME% > "%~dp0s_negatt4_score_a_r3_exit.txt"
claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md completely, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead" --append-system-prompt-file ROLE_S.md --settings role_settings_S.json --permission-mode acceptEdits --model sonnet --effort low --output-format json > "%~dp0session_result_S_NEGATT4_SCORE_A_R3.json" 2> "%~dp0session_err_S_NEGATT4_SCORE_A_R3.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0s_negatt4_score_a_r3_exit.txt"
```

Part B, `docs\loop\private\role_starts\start_s_negatt4_score_b_r3.cmd`: the same lines with these changes: the rem line
names NEGATT4_SCORE_B_R3 (reading check, nat4_rows.py score on the headline and the smoke line, nat4_budgeted_rows.py,
budgeted_score.py, the capped escalation batch, the RESULT file); every `SCORE_A` / `score_a_r3` becomes `SCORE_B` /
`score_b_r3`; the guards are:

```
if not exist ..\_xfer\lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_B_R3.md (echo REQUEST_ROLE_S_NEGATT4_SCORE_B_R3.md missing: stop & exit /b 2)
findstr /c:"TO_FILL" ..\_xfer\lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_B_R3.md >nul && (echo the request still holds TO_FILL: stop & exit /b 2)
if not exist ..\_xfer\S_to_lead\NEGATT4\SCORE_A_R3\NAT4_SCORE_A_R3_DONE.json (echo NAT4_SCORE_A_R3_DONE.json missing: stop & exit /b 2)
if not exist NEG_ATT4\score_r3\MANIFEST.json (echo S\NEG_ATT4\score_r3\MANIFEST.json missing: stop & exit /b 2)
if not exist ..\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json (echo smoke_go.json missing: stop & exit /b 2)
if not exist ..\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json (echo HEALTH_VAL40.json missing: stop & exit /b 2)
if not exist trees\NEGATT4\wt (echo trees\NEGATT4\wt missing: stop & exit /b 2)
if exist ..\_xfer\S_to_lead\NEGATT4\SCORE_R3 (echo S_to_lead\NEGATT4\SCORE_R3 exists already: stop & exit /b 2)
if exist NEG_ATT4\score_r3\headline (echo S\NEG_ATT4\score_r3\headline exists already: stop & exit /b 2)
```

Effort: low as every earlier role S step; if the lead judges Part B's transcription too long for low effort, medium
is the one change, written in the DECISIONS line of step 8.

=== CUT: Part A starts here (written to lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_A_R3.md) ===

# REQUEST_ROLE_S_NEGATT4_SCORE_A_R3 (lead, 2 Dec 2026; negotiation attempt 4, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B7 item 1, B9; D-1221, D-1229)

written: TO_FILL_WRITTEN
answer_by: TO_FILL_ANSWER_BY

You are role S. Step NEGATT4_SCORE_A_R3, unpaid: no API call, no key read by you, no model call (the tokenizer only,
from the local cache, offline), no network. Read ROLE_S.md first and keep its rules. Do not open, print or copy any
card, build, item, prompt, label, key, answer or reply text. Your answers hold counts, digests, paths and fixed names
only: no item id.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Make a folder only with
`py -3.12 -c "import os; os.makedirs(r'PATH', exist_ok=False)"`. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded with its last line, not retried. Do not edit any tool and do not write
a script of your own.

Purpose: the fetch snapshot of attempt 4 at the read time. The lead copied, for each of the ten chunks h01 to h10, the
run folder's light_run_summary.json, plan.json and results\ into
`<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\runs\hNN\`, listed with sizes and SHA-256 in
`gen\NAT4_SCORE_R3\COPY_MANIFEST.json`. nat4_manifest.py checks the copy, reads each pass folder into an answers file
with your bound copy's neg_advisor.py, counts the replies that reached the allowance (nat4_rows.py at-allowance), does
the same for your cloud headline texts and stop reasons, and writes MANIFEST.json (nat4-manifest-v1) for the headline
and SMOKE_MANIFEST.json for the smoke line. No figure is computed in this step.

1. Check your bound working copy. The first must print exactly `87541262f11a53cb367f3015f8b208c9a64a3968`, the second
nothing at all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt status --porcelain --untracked-files=all
```

2. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\COPY_MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_manifest.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat2_score.py" SHA256
```

Expected, in that order: COPY_MANIFEST.json -> TO_FILL_COPY_MANIFEST_SHA256; nat4_manifest.py ->
TO_FILL_NAT4_MANIFEST_SHA256; nat4_rows.py -> 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1;
nat2_score.py -> 7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d.

3. Check your cloud headline ended and your build hand-back is the one recorded; each printed hash must equal the
value after the arrow. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_HEADLINE\NAT4_CLOUD_HEADLINE_HANDBACK.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\NAT4_HANDBACK.json" SHA256
```

Expected: NAT4_CLOUD_HEADLINE_HANDBACK.json -> f9291da2a3dce5be686a7133168783766063604d7c37ef5a4d68173cd73fec94;
NAT4_HANDBACK.json -> dc370ad05fe384cbc932dc49a3b1f73472017dc153293c8877ef5868c78652ca.

4. Make the folders (once each; if one exists, STOP):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_A_R3', exist_ok=False)"
```

5. The manifest. It must exit 0 and its last line must start "NAT4 manifest written". Otherwise record the exit code
and the last line and go to step 7.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_manifest.py --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --copy <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3 --expect-copy-manifest-sha256 TO_FILL_COPY_MANIFEST_SHA256 --nat4 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4 --cloud-handback <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_HEADLINE\NAT4_CLOUD_HEADLINE_HANDBACK.json --cloud-work-root <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\cloud --smoke-work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\smoke_go\work --smoke-cloud-handback <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_SMOKE\NAT4_CLOUD_SMOKE_HANDBACK.json --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\work_a --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json --smoke-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json
```

(The flag list above is the draft interface of blocker 1; the lead replaces it with the helper's final command at
placing, if different.)

6. Hash the two manifests:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json" SHA256
```

7. Check the bound working copy again: the two commands of step 1 (the same expected output).

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_A_R3\S_NAT4_SCORE_A_R3.json` with the Write tool
(do not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copy_head_equals`, `copy_clean`,
`digests_equal` (the six hashes of steps 2 and 3, true or false each, in order), `manifest_exit_code`,
`manifest_last_line`, `manifest_sha256`, `smoke_manifest_sha256`, and the after-check of step 7. Then write
`<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_A_R3\NAT4_SCORE_A_R3_DONE.json` last: `status` "DONE",
`hand_back_sha256` (the certutil hash of S_NAT4_SCORE_A_R3.json). Nothing else: no item id, prompt, label or reply text.
MANIFEST.json, SMOKE_MANIFEST.json, the answers files and the at-allowance lists stay in your S\NEG_ATT4\score_r3
folder: never copy them to S_to_lead.

STOP. Report only: result, the step you stopped at if any, the manifest exit code and the two manifest hashes.

=== CUT: Part B starts here (written to lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_B_R3.md) ===

# REQUEST_ROLE_S_NEGATT4_SCORE_B_R3 (lead, 2 Dec 2026; negotiation attempt 4 scoring, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md FINAL 3694741e (D-1221) B5, B7, B8; RULES_20261201.md rules 13, 19, 20, 21; fetch snapshot TO_FILL_SNAPSHOT_DECISION)

written: TO_FILL_WRITTEN
answer_by: TO_FILL_ANSWER_BY

You are role S. Step NEGATT4_SCORE_B_R3, unpaid: no API call, no key read by you, no model call, no network. Read
ROLE_S.md first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key, answer or
reply text. Your answers hold counts, figures, digests, paths and fixed names only; item and row ids appear only in
PANEL_BATCH.jsonl (step 13), the blind escalation batch rule 21 sends to Seckin.

How to run commands: as in your NEGATT4_SCORE_A_R3 step (one command per tool call, no joining, no cd, no variable
prefix, no shell wrapper, absolute paths, git -C, run once, a non-zero exit recorded with its last line and not
retried). Do not edit any tool, do not write a script of your own, and do not compute any figure yourself: every
number in your RESULT file is a number a tool printed or wrote, copied as it is.

Purpose: one number per arm (B1; Shimmer (quote-checked), QS; Shimmer (quote-checked) plus retrieval, QSR; cloud
reference) on the 40 v2val_1 items at full coverage, every unanswered row counted wrong (rule 20), each figure with
its gate lines beside it; rule 21's budgeted figures under the one shared "not sure" form; the capped blind escalation
batch; and the smoke's 4 items on their own line. nat4_rows.py runs the NEG-READING-A check first and stops (exit 5)
before any input is read if the known sample does not read right; the explicit check in step 4 runs it once more
before anything else.

Fixed values (prereg B3, B6, B7, B8; DECISIONS D-1221, D-1226, D-1227):
- set S\NEG_ATT4\build\sets\val40, 40 items, id digest 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c;
- health HEALTH_VAL40.json a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677;
- bar NEGATT4_BAR.json f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a;
- smoke go smoke_go.json b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 (all four arms go);
- manifest (fetch snapshot) TO_FILL_MANIFEST_SHA256, smoke manifest TO_FILL_SMOKE_MANIFEST_SHA256 (DECISIONS
  TO_FILL_SNAPSHOT_DECISION);
- cloud cut: none (40 of 40, D-1227); seed 20261202; line: read-time.

1. Check your bound working copy: the two commands of your NEGATT4_SCORE_A_R3 step 1 (the same expected output).
Otherwise STOP.

2. Check the inputs, one command each; each printed hash must equal the value after the arrow (case ignored).
Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat2_score.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py" SHA256
```

Expected, in that order: MANIFEST.json -> TO_FILL_MANIFEST_SHA256; SMOKE_MANIFEST.json ->
TO_FILL_SMOKE_MANIFEST_SHA256; HEALTH_VAL40.json -> a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677;
HEALTH_DEV36.json -> fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83; smoke_go.json ->
b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030; NEGATT4_BAR.json ->
f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a; nat4_rows.py ->
11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1; nat2_score.py ->
7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d; nat4_budgeted_rows.py ->
4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88; budgeted_score.py ->
a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34.

3. Make the folders (once each; if one exists, STOP):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3', exist_ok=False)"
```

4. The reading check first (NEG-READING-A; prereg B7 item 1 (1)): the shipped neg_reading_check cases plus the
attempt 4 "not sure" and quote-gate rows on the pinned known sample. Its last line must be PASS. Any other result:
record the printed lines, write no figure, and go to step 15 (no scoring runs after a failed reading check).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt\tools\neg_reading_att4.py check
```

5. Score the headline (read-time line). Exit 0 scored; 5 the reading check refused; 2 an input refused (nothing
written). Record the exit code and every printed line exactly as printed (counts and figures only). On exit 5 or 2 go
to step 15.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py score --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --set <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\val40 --manifest <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json --expect-manifest-sha256 TO_FILL_MANIFEST_SHA256 --health <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json --expect-health-sha256 a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677 --expect-ids-sha256 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c --items 40 --smoke-go <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json --expect-smoke-go-sha256 b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 --bar <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\work --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\SCORE_HEADLINE.json --rows-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\ROWS_HEADLINE.jsonl
```

6. Hash the two outputs:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\SCORE_HEADLINE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\ROWS_HEADLINE.jsonl" SHA256
```

7. Rows for rule 21. In the command, replace ROWS_SHA with the ROWS_HEADLINE.jsonl hash step 6 printed (lower case).
It must exit 0; else record and go to step 11.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py rows --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\ROWS_HEADLINE.jsonl --expect-rows-sha256 ROWS_SHA --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\HEADLINE.jsonl --out-all <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\ALL_INFO.jsonl
```

8. Budgeted scores, headline groups (negatt4-M1, negatt4-M4, negatt4-M10, each per arm), with the seeded escalation
draw. Record the exit code and every printed line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py score --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\HEADLINE.jsonl --seed 20261202 --batch-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BATCH.jsonl --key-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\KEY.private.json --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BUDGETED_HEADLINE.json
```

9. Budgeted scores, the pooled group negatt4-all, information only (no batch, no key; never sent to anyone):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py score --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\ALL_INFO.jsonl --seed 20261202 --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BUDGETED_ALL_INFO.json
```

10. Cap the escalation batch at 30 rows per arm in total over the three groups (B7 item 5), into the hand-back
folder. It must exit 0; record its printed counts.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py cap-batch --batch <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BATCH.jsonl --key <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\KEY.private.json --seed 20261202 --max-per-arm 30 --out <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\PANEL_BATCH.jsonl
```

11. Score the smoke line: the smoke's 4 v2dev_1 items on their own line, never in the headline (prereg B3 item 2, B6
items 2 and 3, rule 20). The tool labels it "the read-time line"; in your RESULT file it is headed "Smoke line (4
v2dev_1 items, mechanical rehearsal, not the headline, no verdict)". Record the exit code and every printed line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py score --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --set <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\smoke --manifest <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json --expect-manifest-sha256 TO_FILL_SMOKE_MANIFEST_SHA256 --health <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json --expect-health-sha256 fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83 --expect-ids-sha256 7a3a20caafa4f521d1977380378ca8704ef2d489596f7ef3a2823670d66beede --items 4 --smoke-go <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json --expect-smoke-go-sha256 b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 --bar <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke\work --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke\SCORE_SMOKE.json --rows-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke\ROWS_SMOKE.jsonl
```

12. Hash the outputs that exist (one command each; record "absent" for a file that does not exist):

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\HEADLINE.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BUDGETED_HEADLINE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BUDGETED_ALL_INFO.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\headline\BATCH.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\PANEL_BATCH.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke\SCORE_SMOKE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\smoke\ROWS_SMOKE.jsonl" SHA256
```

13. Copy byte for byte into `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\` (do not overwrite),
each only if it exists: SCORE_HEADLINE.json, BUDGETED_HEADLINE.json, BUDGETED_ALL_INFO.json, SCORE_SMOKE.json (these
hold counts and figures only, as their tools write them). Use one `py -3.12 -c "import shutil; shutil.copyfile(r'SRC', r'DST')"`
per file. Never copy ROWS_HEADLINE.jsonl, ROWS_SMOKE.jsonl, HEADLINE.jsonl, ALL_INFO.jsonl, BATCH.jsonl,
KEY.private.json, the manifests, the answers files or any work folder: they stay in S\NEG_ATT4\score_r3. PANEL_BATCH.jsonl
is already in SCORE (step 10). Hash each copy with certutil; each must equal its step 6 or step 12 hash.

14. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\RESULT_NEGATT4_SCORE_R3.md` with the Write
tool (do not overwrite). Every number in it is copied from a printed line or from SCORE_HEADLINE.json,
BUDGETED_HEADLINE.json or SCORE_SMOKE.json; no item id, label, key or text. In this order:

  a. The heading, word for word (prereg B7 item 8): "Negotiation attempt 4, v2val_1 (40 items): the beta's final
     negotiation measurement (Seckin 12:17, G-20261202-1218; D-1155). Negotiation is the main measure; the public
     benchmarks are a no-harm check. Shimmer (quote-checked): selected on these test sets (D-1150)."
  b. The code gate line, word for word (prereg B12, D-1221): "code gate on 87541262: failing set is the 11 recorded
     reds plus 292, 339, 395, 530 (gate failed)". It stands beside every figure of this file.
  c. The reading check: step 4's last line and nat4_rows.py's "reading check PASS (n cases)" line.
  d. The headline figures (rule 20, full coverage, every unanswered row wrong): every line step 5 printed, as printed,
     in its order. Under each figure line, directly below it, copy the gate line of each arm named in that line (the
     `<arm> gate: ...` lines step 5 printed at its end) and the code gate line of b. Arm names in this file: "B1 (bare
     model)", "Shimmer (quote-checked)" for QS, "Shimmer (quote-checked) plus retrieval" for QSR (indicator only,
     second arm), "cloud reference" (descriptive only), and the pipeline-alone line with its printed label "not a
     Shimmer claim".
  e. Beside every QS and QSR figure: the took-B1 and agree lines step 5 printed, the line "selected on these test sets
     (D-1150)", and the alpha line (rule 19, D-891, seen items, strict; scorer figures, not BA): "alpha: M1 0.987
     [0.964, 0.998]; M4 0.429 [0.344, 0.533]; M10 0.473 [0.403, 0.561]; RL none. Below the alpha line is not enough.
     Comparisons with alpha are across sets." Beside every RL figure: "RL unhealthy on this set (HEALTH_VAL40)". Beside
     every scaled M1 figure: "M1 ceiling carried from the pilot (section 2.2)".
  f. The bar reading lines step 5 printed (QS the only claim verdict; QSR "indicator only, second arm"), each verdict
     word as printed, with " (gate failed)" where the tool printed it.
  g. Rule 21, per arm and group (negatt4-M1, negatt4-M4, negatt4-M10): BA, coverage, selective accuracy, escalation
     rate, strict accuracy, effective reliability, format failure rate with "at allowance" apart, and BA at budgets
     0, 5 and 10 percent, as step 8 printed them or BUDGETED_HEADLINE.json holds them. Under each arm's rows: its gate
     line and the code gate line. The line "One declared not-sure form for every arm (B7 item 10, D-1200): the same
     instruction sentence, the label value \"not sure\", read as A only through budgeted_score.NOT_SURE_FORMS." If any
     printed line says an arm could not take that form, write beside that arm's budgeted figures "arms not under
     equal conditions" and "not the main comparison". The line "BA never sets a verdict (B7 item 2)." The line "Team:
     not computed; it waits for Seckin's answers to the blind batch (rule 21, B7 item 5); never the model's own score."
     The pooled negatt4-all figures from step 9 under the heading "information only, not the headline".
  h. Empty answers (EMPTY-TAG-A, "boş"): per arm, the counts of each reason in the `rows` lines step 5 printed
     (correct, wrong, abstain, empty, refused, unparsed, missing, outside_label_set, at_allowance), the empty count
     written as "empty (boş) <n>", and refused (a piece the system withheld) on its own line apart from plain empty.
     The listing by item id is ROWS_HEADLINE.jsonl in your S\NEG_ATT4\score_r3\headline folder (reason "empty"); write its
     path and SHA-256, never its ids. The next validation or pilot reads it again (`--recheck`).
  i. The escalation batch: the number of rows in PANEL_BATCH.jsonl per arm as step 10 printed, and its SHA-256.
  j. The late line: "not finished at this snapshot: <n>" from step 5's first line. If n is not 0, the line "those
     items are read later on their own line (rule 13)".
  k. The smoke line under the heading of step 11, every line step 11 printed, each with its gate lines and the code
     gate line as in d, and the line "smoke rows are not in any headline figure; the bar reading here is not a
     verdict".

15. Check the bound working copy again: the two commands of step 1 (the same expected output).

16. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\S_NAT4_SCORE_R3.json` with the Write tool (do
not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copy_head_equals`, `copy_clean`, `digests_equal`
(step 2, true or false each, in order), `reading_check_last_line`, and for steps 5, 7, 8, 9, 10 and 11 the exit code
and every printed line, the hashes of steps 6 and 12, `rows_listing_path` (ROWS_HEADLINE.jsonl's full path) and the
after-check of step 15. Nothing else: no item id, label, key or text.

17. Last, write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3\NAT4_SCORE_R3_DONE.json`: `status`
"DONE" (or "STOP" with the step), and `files`: for each file in the SCORE folder (RESULT_NEGATT4_SCORE_R3.md,
S_NAT4_SCORE_R3.json, SCORE_HEADLINE.json, BUDGETED_HEADLINE.json, BUDGETED_ALL_INFO.json, PANEL_BATCH.jsonl,
SCORE_SMOKE.json) its name and the certutil SHA-256 you take of it now, one certutil command each.

Never, in this step: call an API or a model; run any command twice or with other flags; rescore with another
`--line`, `--cloud-cut`, seed or set; drop, skip or leave unscored any arm, item or row (rule 20: every arm gets a
number; a gate result stands beside a figure, never in its place); call a figure "not read", "no score" or "puansız";
label any escalation row yourself or ask a model to (no AI panel for attempt 4, B7 item 5); open or print a reply,
prompt, key, label or item text; copy a rows file, a key file, a manifest or an answers file to S_to_lead; overwrite
any file; edit a tool or write a script.

STOP. Report only: result, the step you stopped at if any, the exit codes of steps 4, 5, 8 and 11, and the
"not finished at this snapshot" count.
