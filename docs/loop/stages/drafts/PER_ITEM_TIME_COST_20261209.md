# Per-item time and cost of the research-preview runs (9 December 2026)

Built from records only. No machine was started, no provider was called, the verify gate was not run, and no reply, answer, answer key, item file or role folder was opened. Figures are copied or summed from the files named beside them; nothing is estimated. "not recorded" means no record I read holds the figure.

The result table is docs/loop/private/BETA_FINAL_TABLE_20261203.md (rows 1 to 13). The release note is docs/release/drafts/RELEASE_NOTE_v0.9-preview_TEXT.md ("Measured results" and the gate line). A "preview run" here is any run whose figure appears in either.

## How each number was read

- Machine name, type, hourly rate, step timings: `output/light_runs/<RUN>/**/light-*/light_run_summary.json`, fields `machine.name`, `machine.instance_type`, `machine.hourly_rate`, `timing.*` (activation, remote, terminate, total, stopped_at_deadline).
- Run-stage seconds (model time on the machine): `results/status.json`, `stages[stage=run].seconds`.
- Prompts planned per machine: `plan.json`, sum of `items.list[].b1.replay.prompt_count`; arms from `plan.json` `arms`; entries that ran and their exit codes from `results/run_results.json`.
- Billed minutes and USD per machine: `docs/loop/private/budget_ledger.jsonl`, the `termination` line for that `instance_name`, fields `actual_minutes` and `actual_cost`; rate from `price_usd_per_hour`, type from `type`, purpose from `purpose`.
- Wall time: first `launch_requested_utc` to last termination `time_utc` among the run's machines (ledger).
- Machines that left an empty folder or none (a refused launch) are taken from their ledger termination line alone, matched by `purpose`.
- Claude role sessions: `docs/loop/private/role_starts/session_result_<NAME>.json`, fields `total_cost_usd` and `duration_ms`, model from the `modelUsage` keys. Every file says `costBasis: "list"`, so these are list-price figures, not an invoice. Sessions are linked to a run by their file name only.
- Cloud model API spend: the lead's Result lines in docs/loop/DECISIONS.md (cited by time and current line number).
- All machines in this note are `gpu_1x_a10` at 1.29 USD per hour (ledger `type`, `price_usd_per_hour`; summary `machine.hourly_rate`). The ledger's suite fixture runs at 0.75 USD per hour are not part of any preview run.
- Tool: tools/loop/speed_table.py (the scratchpad helper copied in, now recursive, tolerant of empty folders, ledger-only machines by `RUN_DIR::PURPOSE_REGEX`, and `--sessions`). Example: `py -3.12 tools/loop/speed_table.py output/light_runs/ND36C3 "output/light_runs/CAUSAL_RAT/run::causal-rat-run-.*"`.

## Main table

Machine USD is the ledger sum. "All USD" adds cloud API spend and the Claude role sessions linked to the run. Per-item figures divide by the item count in the Items column. Minutes are billed machine minutes unless marked wall.

| Run (table row) | Items | Wall min | Machines | Billed min | Machine USD | Cloud API USD | Claude sessions USD | Billed min per item | Wall min per item | Machine USD per item | All USD per item |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev36 before the fix, ND36 at 814ce7f8 (row 1 "pre-fix") | 36 prompts run (P26 scored) | 608.9 (d01 on 2 Dec night, d02 to d09 on 3 Dec morning: 118.2) | 9 | 267 | 5.7405 | 0 (cloud reused from attempt 3) | 35.44 | 7.42 | 16.91 (3.69 for d02 to d09 over 32) | 0.1595 | 1.144 |
| dev36 C1, ND36C at 8b0e1adb (rows 1, 2) | 26 | 84.9 | 3 | 200 | 4.3000 | 0 (reused) | 25.47 (13.71 without the Fable cause study) | 7.69 | 3.27 | 0.1654 | 1.145 |
| dev36 C2, ND36C2 at ce57a0e1 (rows 1, 2, 12) | 26 (plus a 2-prompt smoke) | 86.2 (main 64.2) | 6 (smoke + 5) | 227 (main 206) | 4.8805 (main 4.4290) | 0 (reused) | 18.10 | 8.73 (main 7.92) | 3.32 (main 2.47) | 0.1877 (main 0.1703) | 0.884 |
| dev36 C3, ND36C3 at 12166d2b (rows 1, 2) | 26 (plus a 2-prompt smoke) | 82.7 (main 55.6) | 6 (smoke + 5) | 210 (main 190) | 4.5150 (main 4.0850) | 0 (reused) | 11.58 | 8.08 (main 7.31) | 3.18 (main 2.14) | 0.1737 (main 0.1571) | 0.619 |
| Negotiation attempt 3, local arms at 02269d72 (bare model and cloud arms reused by every dev36 run; release note "reading before it") | 36 planned, 26 ran | 732.5 (first wave 94.7; c1 and c2 retried next morning) | 9 | 511 | 10.9865 | 2.0213 | 1.18 | 14.19 (19.65 over 26 ran) | 20.35 | 0.3052 | 0.394 |
| Causal registered B1 pass, CAUSAL_B1 at 7eef5b61 (row 5 "before", 35 of 144) | 269 prompts (CLadder 144, Corr2Cause 125) | 28.4 | 2 | 56 | 1.2040 | 0 | see registered group below | 0.21 (0.39 over the 144 CLadder) | 0.11 | 0.0045 | not split |
| Causal registered E pass, CAUSAL_SHIMMER at 35ecbe91 (the registered arm row 3 points to) | 269 (run twice: 538 prompts) | 162.6 | 4 | 271 | 5.8265 | 0 | see registered group below | 1.01 | 0.60 | 0.0217 | not split |
| Causal fix1, CAUSAL_FIX1 at 35ecbe91 (rows 3, 4) plus its fields smoke (e81b90e9) | 120 planned, 110 ran | 106.6 (smoke 18.0 before it) | 2 (run + smoke) | 126 (107 + 19) | 2.7090 (2.3005 + 0.4085) | 0 | 36.52 (25.15 without the Fable cause study) | 1.05 (1.15 over 110 ran) | 0.89 | 0.0226 | 0.327 |
| Causal fix2, CAUSAL_FIX2 at e222381a (rows 5, 6) | 204 (Corr2Cause E 30, B1 30; CLadder background B1 144) | 88.2 | 8 (4 smokes, 3 runs, 1 background check) | 176 | 3.7840 | 0 | 12.61 | 0.86 | 0.43 | 0.0185 | 0.080 |
| Causal rationale, CAUSAL_RAT at e8e591ff (rows 11a, 11b) | 40 prompts (table: 38 ran) | 140.3 (run part 71.2) | 4 (smoke, c2c, refused clb, clb retry) | 92 | 1.9780 | 0 | 16.12 to 4 Dec (plus 5.59 on 9 Dec, still growing) | 2.30 | 3.51 | 0.0495 | 0.452 |
| ContraDoc split fix, CD_SPLIT2 (row 10) | 12 document runs (6 after at 8e47dce9, 6 before at 6bb93265) plus a 1-document smoke | 58.2 | 5 | 127 | 2.7305 | 0 | 1.24 | 10.58 | 4.85 | 0.2275 | 0.331 |
| ContraDoc n41, CD_N41 at 35ecbe91 (release note 6, 6, 8) | 14 documents, each B3 and B1 | 60.1 | 3 (one refused first launch) | 108 | 2.3220 | 0.3170 | 1.37 | 7.71 | 4.29 | 0.1659 | 0.286 |
| Final gate #333 at 935d6673 (release note gate line) | 636 checks | 62.7 | 1 | 63 | 1.3545 | 0 | not recorded | 0.10 | 0.10 | 0.0021 | 0.002 |
| Negotiation attempt 4, NEGATT4 at 87541262 (not in the table or the note; see Disagreements) | 40 | 142.2 | 11 (smoke + 10 chunks) | 448 | 9.6320 (plus its gate 1.4620) | 2.5562 | 2.45 | 11.20 | 3.55 | 0.2408 | 0.366 (0.403 with its gate) |

Rows with no machine (Claude sessions only, no per-item machine time):

| Table row | Items | Claude sessions USD | Session minutes | Source sessions |
|---|---|---|---|---|
| 7 pySBD splitter | 20 documents | 1.47 | not recorded (duration_ms reads 0.0 min) | B_CONTRADOC_PYSBD |
| 8 parser audit | 144 + 60 replies | 4.13 | 7.0 | B_PARSER_TABLES, C_PARSER_JSON, C_PARSER_JSON_R2 |
| 9 ContraDoc two-document look | 2 documents | 1.78 | 3.9 | B_CONTRADOC_LOOK |
| 12 dev36 restore of dropped entries | 26 items, 19 chunks | 2.23 | 11.7 | S_ND36_RESTORE, _RESTORE2, _RESTORE3, _RESTORE3B, S_RESTORE_SRC |
| 13 2x2 causal test | not run | 0 | 0 | none |

Registered causal group (both registered passes): 22 sessions, 117.87 USD, 91.3 minutes (B_CAUSAL_B1_STAGE and _R2, B_CAUSAL_R2_SEAL to SEAL7 and _FINISH, B_CAUSAL_SHIMMER_STAGE, _R2, _CS2, C_CAUSAL_B1_REPLIES, C_CAUSAL_SCORE, C_CAUSAL_READABLE, C_CAUSAL_FABLE_PREP, FABLE1, FABLE2, FABLE_AGREE, C_CAUSAL_CAUSE1, CAUSE2). Four Fable sessions (FABLE1, FABLE2, CAUSE1, CAUSE2) are 108.04 of it; the rest is 9.83. Its supporting leakage machines on 2 Dec (ledger purposes suite-run, instance names shimmer-loop-suite-causal-leak-20261202t101721, -leak2-...t162623, -leak2-...t182952, -bcheck-...t211011): 120 + 100 + 49 + 25 = 294 billed minutes, 6.3210 USD. Together with both registered passes: 621 billed minutes, 13.3515 USD machine, about 0.050 USD and 2.31 billed minutes per item over 269.

## Per run: sources and notes

dev36 before the fix (ND36). Folders output/light_runs/ND36/light-*-814ce7f8 (9), purposes nd36-d01 to nd36-d09, one plan entry of 4 prompts each, all exit 0. Run-stage 9349.2 s, remote 12402.8 s. Summary reason "dev36 new Shimmer re-run ... B1 and cloud reused from attempt 3 (D-1249)". Claude sessions S_ND36_BUILD, D01_CHECK, D_DIAG, SCORE, V2, SIDE, FABLE_PREP, FABLE1, FABLE2, FABLE_AGREE, EXTRA1, EXTRA2 (35.44 USD, 37.4 min; FABLE1, FABLE2, EXTRA1 Fable, EXTRA2 Opus are 33.66 of it; the purpose of EXTRA1 and EXTRA2 is not stated in what I read).

dev36 C1 (ND36C). 3 machines nd36c-m1 to m3; prompts 9, 9, 8; 9 entries exit 0; run-stage 9669.6 s. Matches the 3 December speed note (7.69 min and 0.165 USD per item). Sessions S_ND36C_BUILD, BUILD_R2, SCORE, SCORE_R2, R2_READ_PREP, R2_READ1, R2_READ2, R2_READ_AGREE, R2_THIRD, CAUSE_FABLE. The two blind readers judged 104 items (4 arms of 26, per the READ1 session result), 0.095 USD per judged item.

dev36 C2 (ND36C2). Smoke nd36c2-smoke (2 prompts, deadline stop true but exit 0), m1 to m5 (6, 5, 5, 5, 5 prompts = 26). Two further folders (light-20261203T191706 and T191748) hold only a summary with no machine and no ledger line: no launch, no cost. m3 stopped at its deadline (`timing.stopped_at_deadline` true) with both entries exit 0. Run-stage 8655.0 s (main 8233.8). Sessions S_ND36C2_BUILD, SCORE, READ_PREP, READ1, READ2, READ_AGREE, THIRD. The readers judged 130 items (5 arms of 26), 0.095 USD per judged item.

dev36 C3 (ND36C3). Smoke nd36c3-smoke (2 prompts, deadline stop true), m1 to m5 (6, 5, 5, 5, 5 = 26), all exit 0; m3 deadline stop true. Run-stage 8001.2 s (main 7603.3). Sessions S_ND36C3R_BUILD, S_ND36C3_CAUSE (Opus cause study before the run, 1.33), SCORE, READ_PREP, READ1, READ2, READ_AGREE, THIRD. Readers judged 78 items (3 arms of 26), 0.094 USD per judged item.

Attempt 3. Folders output/light_runs/light-20261201T2319..T2326-02269d72 and light-20261202T1109/T1110-02269d72, ledger purposes negatt3-smoke, -c1 to -c6, -c1-r, -c2-r. c1, c2 and both retries have no results (c1 and c2 billed 10 and 8 minutes; the retries 22 each, `NEGATT3_c12_logs/exit.txt` "exit -1"). c3 to c6 ran 44 prompts, exit 0 (c3, c4 deadline stop). Items: "10 of 36 items (c1, c2) never ran" (DECISIONS.md 2026-12-02 12:00, line 10976). Cloud reference: smoke 0.2048 USD and chunks 1.8165 USD, together 2.0213 (DECISIONS.md 2026-12-02 11:14 and 11:25, lines 10954 and 10959). Sessions S_NEGATT3_* (7, 1.18 USD). Its per-item figure covers attempt 3 itself; dev36 reuses its bare-model and cloud replies without new machine time.

Causal registered B1 (CAUSAL_B1). causal-b1-m1 and -m2, 135 and 134 prompts, 6 entries exit 0, run-stage 2111.9 s. Item split CLadder 144, Corr2Cause 125 from DECISIONS.md 2026-12-03 09:59 (line 11307).

Causal registered E (CAUSAL_SHIMMER). First pass causal-shimmer-m1, -m2 (every entry 900.1 s, both deadline stop true), then the full retry causal-shimmer-r-m1, -r-m2 (9 entries each, exit 0). DECISIONS.md 2026-12-03 11:14 (line 11319): "a full second pass of all 269 prompts, E uses only the second pass". The retry alone: 156 billed minutes, 3.3540 USD, 0.0125 USD per item.

Causal fix1 (CAUSAL_FIX1). causal-fix1-one: 12 entries of 10 prompts planned, 11 ran (cf1_m2f has no timer row), `stopped_at_deadline` true. Fields smoke causal-fields-smoke: 2 entries of 5. Sessions B_CAUSAL_FIX1_STAGE, B_CAUSAL_FIELDS_STAGE, C_CAUSAL_FIX1_SCORE to SCORE_R4, READER1_R4, READER2_R4, AGREE_R4, THIRD_R4, FINAL_R4, C_CAUSAL_CAUSE_FABLE (Fable cause study after fix1, 11.37). Readers judged 213 items (60, 60, 34, 59), 0.071 USD per judged item.

Causal fix2 (CAUSAL_FIX2). Subfolders c2c-smoke/e and /b1 (4 prompts each), c2c-run/e (30, 57 min, 1.2255 USD, deadline stop true, 3 entries exit 0) and /b1 (30, 17 min, 0.3655), clb-smoke/e and /b1 (4 each), clb-run/b1 (144, purpose causal-fix2-clb-run-b1-r, 25 min, 0.5375). There is no clb-run/e: SMOKE_GATE_clb_FAIL.json. Background leakage check: ledger shimmer-loop-suite-cladder-bgcheck-20261203t165914, 15 min, 0.3225. Per arm: Corr2Cause E 1.90 min and 0.0409 USD per item; Corr2Cause B1 0.57 min and 0.0122; CLadder background B1 0.17 min and 0.0037. Smokes are 62 of the 176 minutes. Sessions C_CAUSAL_FIX2_BUILD, BUILD_CLB, TD, SCORE, SCORE_R2, SCORE_R3, B_CLADDER_BG_SEAL, FINISH, XFER.

Causal rationale (CAUSAL_RAT). smoke/e (2 prompts, 18 min, 0.387), run/c2c (20 prompts, 38 min, 0.817), run/clb first try (folder light-20261203T231022 holds only a summary with `timing.error` "InvalidPreparation"; ledger causal-rat-run-clb billed 5 min, 0.1075), run/clb retry causal-rat-run-clb-r (20 prompts, 31 min, 0.6665). All 4 entries that ran show exit 0. Sessions C_CAUSAL_RAT_BUILD, SCORE, SCORE_R2, SCORE_R3, READER1, READER2 to 4 December (16.12); C_CAUSAL_RAT_AGREE (1.17), C_CAUSAL_RAT_THIRD (2.52) and C_CAUSAL_RAT_FINAL (1.90) were written on 9 December from 23:09, after the table, while this note was being built; the rationale reading is still running, so this figure may grow.

ContraDoc split fix (CD_SPLIT2). Arms B3 only (`plan.json` `arms`), so no prompt counts; items are documents. cd-split2-after-a and -b (8e47dce9, 3 documents each, 51 min, 1.0965 USD, 8.50 min and 0.1827 USD per document), cd-split2-before-a and -b (6bb93265, 3 each, 58 min, 1.2470 USD, 9.67 min and 0.2078 per document), smoke (1 document, 18 min, 0.387). All 13 entries exit 0. Sessions B_CD_SPLIT2_STAGE, B_CD_SPLIT2_SCORE.

ContraDoc n41 (CD_N41). cd-n41-m1 first launch (folder light-20261203T091518 empty, ledger 5 min, 0.1075), cd-n41-m1 again and cd-n41-m2: 7 documents each, both arms per document (B3 entry timer 187.6 to 324.5 s, B1 39.4 to 74.8 s), 28 entries exit 0. Cloud arm: "sent 14 of 14, spent 0.3170 of 3.00 USD" (DECISIONS.md 2026-12-03 09:27, line 11295). Sessions B_CDFRESH_N41_STAGE, B_CDN41_SCORE.

Final gate #333. Ledger shimmer-loop-suite-gate-final333-20261203t123816: 63 min, 1.3545 USD, 12:39:18 to 13:42:02 UTC. Check count 636 from the release note and SPEED_TODAY_20261203.md (job_report.json under external/s05/GATE_FINAL333_20261203/results, not reopened here).

Attempt 4 (NEGATT4). Smoke negatt4-smoke and chunks negatt4-h01 to h10 (h08 relaunched as light-20261202T195556; folder light-20261202T192118 has no machine and no ledger line). 12 prompts per machine in two entries (qs, qsr), 22 entries exit 0, run-stage 18902.5 s. 40 items from DECISIONS.md 2026-12-03 03:26 (line 11269). Cloud: smoke 0.2723 USD and headline 2.2839 USD (DECISIONS.md 2026-12-02 19:15 and 19:34, lines 11150 and 11156). Its gate: shimmer-loop-suite-gate-negatt4-20261202t123402, 68 min, 1.462. Sessions S_NAT4_BUILD, CLOUD_SMOKE, SMOKE_GO, CLOUD_HEADLINE, S_NEGATT4_SCORE_A to SCORE_B_R3B, SIDE_R3B (2.45 USD, 77.1 min).

## What could not be found or is not recorded

- No per-item or per-prompt timer exists. The finest timer is the plan entry (`run_results.json` `seconds`); per-item minutes above are billed minutes divided by items.
- Billed minutes and cost exist per machine only. Several machines carry entries for more than one arm (CD_N41 B3 and B1), so per-arm cost there is not recorded.
- The lead's own Claude session cost (planning, launching, writing the table) is not recorded anywhere I read. Only role sessions have a session_result file.
- Final gate: no Claude session cost recorded; no session_result file names it.
- Two of the 40 rationale prompts did not run (table row 11b), but `run_results.json` shows only entries, all exit 0; the two missing calls cannot be seen in the records I read.
- Fix1: which set lost the 10 prompts of the unrun entry cf1_m2f is not in the records I read.
- Rows 7, 8, 9, 12 used no machine; their only cost is Claude sessions. B_CONTRADOC_PYSBD has `duration_ms` reading 0 minutes, so its time is not recorded.
- Attempt 3 c1 and c2 retries were billed (44 minutes, 0.946 USD) but left no results folder content; nothing records why beyond "exit -1".
- The background-sentence build (CLADDER-BACKGROUND-A) ran in role sessions; its laptop time is not recorded.
- The cloud model on the causal sets: none recorded, as the release note says.

## Disagreements with the release note or the result table

1. Spend: the release note says "about 748 USD of the 765 USD ceiling"; the table says "Spend 751.30 USD of the 765 ceiling" at 01:10 on 4 December. The two documents disagree. I did not recompute the guard's total, which uses more than the ledger termination lines.
2. Fix1 (rows 3 and 4): the table gives n = 60 per set. The machine planned 120 prompts but stopped at its deadline after 110 (11 of 12 entries). The table and note do not say that 10 prompts never ran, or how they were counted.
3. Attempt 4: the release note says "negotiation validation ... not measured in this release", yet attempt 4 produced a scored headline on v2val_1, 40 items, on 3 December 03:26 (DECISIONS.md line 11269). Either the note means a different validation or the wording needs a look; attempt 4 has no row in the table and no line in the note.
4. ND36C3 records: every ND36C3 summary's `system.reason` reads "dev36 coherent rerun C2 ... (D-1326)", the C2 text, although the folders are C3 at 12166d2b. The figures are unaffected; the label in the record is wrong.
5. dev36 C2 and C3 rows say 26 items; the machines also ran a 2-prompt smoke each, billed 21 and 20 minutes, which the rows do not count. Per item including the smoke: C2 8.73 min and 0.188 USD, C3 8.08 min and 0.174 USD; main runs alone: 7.92 and 0.170, 7.31 and 0.157.
6. The gate line (63 billed minutes, 1.35 USD, 636 checks) matches the ledger. The C1 per-item figure in SPEED_TODAY_20261203.md (7.69 min, 0.165 USD) matches. Row 5 (144), row 6 (30), row 10 (6 new documents, 6 of 6 clean, B3 only) and the n41 14 documents all match the plan and run records.

## Plain statement

On the A10 at 1.29 USD per hour, one dev36 negotiation item costs about 7.3 to 7.9 billed machine minutes and 0.16 to 0.17 USD of machine time; with the Claude reading sessions it is 0.6 to 1.1 USD per item, so the reading, not the machine, is most of the cost. A causal item costs 0.004 to 0.05 USD of machine time (bare model cheapest, the calculator E about 0.02 to 0.04). A ContraDoc document costs about 0.17 to 0.23 USD of machine time. The gate costs 0.002 USD per check.
