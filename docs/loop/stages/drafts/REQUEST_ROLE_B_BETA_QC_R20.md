# REQUEST_ROLE_B_BETA_QC_R20

id: REQ-BETA-QC-R20-20261202
written: 2026-12-02 (lead helper; G-20261202-1352, supervisor on Seckin's rule 20 and his 11:56 decision; supersedes the unstarted st_b-only draft REQ-BETA-SEMTAB-R20-20261202)
answer_by: 90 minutes after the start (the first line of ACK within 5 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\BETA_QC_R20\ACK-REQ-BETA-QC-R20-20261202.md` (one line: "taken" and the time from your own clock) before step 1. Make the folder first with the folder command below.

How to run commands (your Bash refuses compound commands and environment-variable prefixes): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, never use `cd`, never put `NAME=value` before a command. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. Every Python scoring step runs through the wrapper `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\beta_qc_r20\kmp_run.py` (called KMP; it sets KMP_DUPLICATE_LIB_OK inside Python and runs the named script with its arguments unchanged): `py -3.12 -X utf8 <KMP> <script> <args>`. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\BETA_QC_R20\BLOCKED.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Do not print or open any reply, label, gold row, key or per-item text. Your answer carries counts, figures and digests only.

Purpose (RULES_20261201 rule 20, D-1143; Shimmer's default since 2 Dec 11:56, D-1150): the three beta validation readings were scored once by you on 1 Dec with plain Shimmer:
- cd (ContraDoc, set contradoc_val34, 34 documents; REQ-BETA-SCORE-CD-20261201, hand-back BETA_CD),
- st_a (SciTab A, set scitab_val2c, 95 claims, 23 tables; REQ-BETA-SCORE-ST_A-20261201, hand-back BETA_ST_A),
- st_b (SEM-TAB B, set semtab_b30, 338 claims, 30 tables; REQ-BETA-SCORE-ST_B-R3-20261201, hand-back BETA_ST_B_R3).
This request re-scores the same saved runs, no new run, for each of the three readings with:
(a) `beta_read_r20.py`, which imports the pinned beta_read.py unchanged and turns the coverage line into a gate beside the figure (bare B1, cloud and plain Shimmer; unanswered counts wrong);
(b) `quote_read.py`, the quote-checked composition (d) of the same B3 runs and B1 passes (shimmer_system / quote_read.build_quote_arm).
Every figure is labelled "re-scoring under rule 20 of a run read on 1 Dec; post hoc, rule changed after results were seen". The 1 Dec plain-Shimmer rows stay as the old result and are not relabelled. The beta sets are indicator only.

## Code

Bundle `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\beta_qc_r20\shimmer_beta_semtab_r20.bundle`, SIZE 436799 bytes, SHA-256 20f845c01b01e228377a6662693f3a413fb2fdb157954d30dda6e5e086445286, ref `refs/heads/xfer/beta-semtab-r20` at commit 5f4463643bfe1812130aa2ded8e8796c4b95edb0 (tree bec31ce6cfa7c2980c55eaeda2badc417b2448b9), prerequisite af891098 (held by your store since REQ-ADAPTER-STEP1-READ). The file and ref names say semtab; the commit carries all three readings.

## Steps

1. Code. Check the bundle's size and SHA-256 (mismatch: STOP). `git -C <your store> bundle verify <bundle>` (non-zero: STOP). `git -C <your store> fetch <bundle> refs/heads/xfer/beta-semtab-r20:refs/remotes/lead/beta-semtab-r20`. `git -C <your store> rev-parse refs/remotes/lead/beta-semtab-r20` must print 5f4463643bfe1812130aa2ded8e8796c4b95edb0 and `git -C <your store> rev-parse "refs/remotes/lead/beta-semtab-r20^{tree}"` must print bec31ce6cfa7c2980c55eaeda2badc417b2448b9 (else STOP). Make a new detached worktree of it in a new empty folder `<USER_HOME>\local\shimmer-roles\B\beta_qc_r20_wt` (called SCORE_WT) with LF bytes (autocrlf off); no local edit, change no other ref.
2. Hashes (SHA-256 of the checked-out files in SCORE_WT; any difference: STOP):
   - benchmark/baselines/beta_read.py eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67
   - benchmark/baselines/beta_read_r20.py 7247346ca00c47d03054c9ba78efaf5682c93ceae1d205670c6254ee52b618ae
   - benchmark/baselines/beta_read_r20_checks.py 67af2c70159e8596113d2802f1997596f755c116f7083f3f6193fa8720ace8bc
   - benchmark/baselines/quote_read.py dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc
   - benchmark/baselines/quote_read_checks.py 081a275bd2bad0fd19eff61a3b994536f0919ddf397fd2fa65e33f7a0bc3074c
   - benchmark/baselines/fallback_read.py 21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa
   - benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957
   - config/cloud_reference_sets.json 1ed5c1936a0a3592ae20d26707cb720076a44189c70123aaf3998bc36ef35211 (its contradoc_val34, scitab_val2c and semtab_b30 entries equal the ones at cf07f9bd you scored with on 1 Dec)
   - tools/miss_diagnosis.py 505d9d724a6ac48987f96154f659cb381f14eee54928ca2043458083cf3448b8
   - tools/chance_test.py ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061
   - tools/score_negotiation.py 53125b389ae8129c02adb5ccd850fe0f6c6419e6626590d84c942e6d1a18cc22
   - benchmark/adapters/common/records.py b42ba1f7357328b71baf314463966b13366930687cf72f76b834633f3a66c89f
   Also: KMP has SHA-256 74b2db86e21b4d1d1409935ff60eb6ae397de7126287d9c819631209d2cfff67 (else STOP).
3. Checks, each once: `py -3.12 -X utf8 <KMP> SCORE_WT\benchmark\baselines\beta_read_r20_checks.py` and `py -3.12 -X utf8 <KMP> SCORE_WT\benchmark\baselines\quote_read_checks.py`. Record the last line of each; a failure: STOP.
4. Inputs: for each reading, the ones your 1 Dec call used, unchanged, from your own pool. Check every digest named here and every file of the six manifests by SHA-256 (a difference or a missing file: STOP).

   | reading | set file (`--set-file`, your own BETA_VAL `cloud\<set>\set_ids.json`) | cloud prompts (`--cloud-prompts`, `cloud\<set>\b1_prompts.json`) | delivered runs (MANIFEST.json) | cloud folders (MANIFEST.json) | B3 / B1 bundles |
   |---|---|---|---|---|---|
   | cd | contradoc_val34, 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05 | 5a28553a2cfeb80dc31116ae0ebb4d266f8b34a9a3a3403a650ef8286efa1448 | `lead_to_B\beta_cd_val` | `lead_to_B\beta_cd_val_cloud` | 34 / 34 |
   | st_a | scitab_val2c, d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61 | a0d71d8c9c1a41b4067a1e88a42e2ff6a46abc36e8b6264e65f210676a3e6c87 | `lead_to_B\beta_st_a` | `lead_to_B\beta_st_a_cloud` | 23 / 23 |
   | st_b | semtab_b30, 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550 | 8d0805e91eb587d40eff9d54262334e05106c7b9b06b1a9608b2fbe08a67ff79 | `lead_to_B\beta_st_b` | `lead_to_B\beta_st_b_cloud` | 30 / 30 |

   (All `lead_to_B` paths are under `<USER_HOME>\local\shimmer-roles\_xfer\`.) Keys: each set's keys as on 1 Dec. B3: your 1 Dec `RUNS_B3.json` per reading (the `--b3-runs` map built with `tools/miss_diagnosis.py` `resolve_run`, key `run_dir`). B1: your unpacked `--b1-pass` PROMPTS RUN pairs per reading (PROMPTS `<unpacked>\replay_prompts.json`, RUN `<unpacked>\evidence\b1\groups`), in bundle order. If a RUNS_B3.json or unpacked folders are gone, rebuild them exactly as steps 4 and 5 of the 1 Dec request for that reading said (into new empty folders of your own) and report that you did. Report the SHA-256 of each RUNS_B3.json and the count of B3 runs and B1 pairs per reading. A B3 run or a B1 pass missing for any item of a set: do not score that set, record which and how many, and go on with the other sets.
5. Score (a), once per reading, in the order cd, st_a, st_b. Every `--out` must not exist. Write into a new work folder `<USER_HOME>\local\shimmer-roles\B\beta_qc_r20_work` (called WORK). For reading R (`cd`, `st_a`, `st_b`) with its set's cloud folder CLOUD (`beta_cd_val_cloud`, `beta_st_a_cloud`, `beta_st_b_cloud`):

```
py -3.12 -X utf8 <KMP> SCORE_WT\benchmark\baselines\beta_read_r20.py read --reading R --set-file <set_ids.json> --keys <KEY> [<KEY> ...] --b3-runs <RUNS_B3.json> --b1-pass <P01> <R01> ... --cloud-prompts <b1_prompts.json> --cloud-direct <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\CLOUD\judge_direct --cloud-reason <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\CLOUD\judge_reason --k 1 --out WORK\BETA_QC_R20_<R>_REPORT.json
```

   The first printed line must be "beta_read_r20: rule 20 (D-1143), known sample read ..."; the log line "beta_read k=1 reading=R set=<set> set_sha256=..." must appear before any figure (its set_sha256 must equal the set file digest of step 4). Exit 4 or 2: record it, do NOT run it again, go on with the next call.
6. Score (b), once, the quote-checked composition (d) of the same B3 runs and B1 passes for the three sets in one call (no cloud arguments; quote_read takes the document text from the runs' saved model calls when no doc text folder is given), the block repeated per set in the order cd, st_a, st_b:

```
py -3.12 -X utf8 <KMP> SCORE_WT\benchmark\baselines\quote_read.py read --reading cd --set-file <cd set_ids.json> --keys <KEY> ... --b3-runs <cd RUNS_B3.json> --b1-pass <P01> <R01> ... --reading st_a --set-file <st_a set_ids.json> --keys <KEY> ... --b3-runs <st_a RUNS_B3.json> --b1-pass ... --reading st_b --set-file <st_b set_ids.json> --keys <KEY> ... --b3-runs <st_b RUNS_B3.json> --b1-pass ... --k 1 --out WORK\BETA_QC_R20_QUOTE_REPORT.json
```

   If the one call refuses as a whole for its argument form, run it once per reading instead (`--out WORK\BETA_QC_R20_QUOTE_<R>_REPORT.json`) and say so. A set it marks "not scored: no quote fields", or a refusal: record the line and exit code; do not run it again. Leave out of this call any set step 4 held back.
7. Hand-back to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\BETA_QC_R20\`: `BETA_QC_R20_RESULT.md`, its first line the label "re-scoring under rule 20 of a run read on 1 Dec; post hoc, rule changed after results were seen", then per reading (cd, st_a, st_b):
   - the printed lines of both calls (counts and figures only), their exit codes, the reports' SHA-256 and sizes, each log line's time and set_sha256;
   - per arm (plain Shimmer B3, bare B1, cloud direct and reason, and quote-checked (d)): the figure with its interval, the not-answered count of the set size (34, 95, 338), the `gate` text of beta_read_r20 beside it, and the chance test as printed; for (d) also its coverage, the counts where its rule 2 applied (kept Shimmer, took B1) and the paired difference against B1 as printed;
   - the 1 Dec figures beside them as the old result (cd: Shimmer 0.6471, B1 0.7941, cloud 0.8529; st_a: Shimmer no figure, 5 of 95 not answered; st_b: Shimmer no figure, 44 of 338 not answered, B1 0.7772, cloud 0.9076), with any 1 Dec arm not listed here copied from your own BETA_CD, BETA_ST_A and BETA_ST_B_R3 result files;
   - the counts: B3 runs found, B1 passes read, cloud groups read (of 2), and any set held back in step 4 with the reason.
   Then `DONE.json`: `{"status": "DONE" or "PARTIAL" or "BLOCKED", "exit_codes_r20": {"cd": N, "st_a": N, "st_b": N}, "exit_code_quote": N, "result_sha256": "<SHA-256 of the result file>"}`. Do not copy the reports, rows, keys, RUNS files or bundle maps into `_xfer`; they stay in your pool. Rule 21 budgeted rows are not part of this request (no per-item rows capture exists for the beta readings).
8. STOP. Do nothing further.

## Notes for the lead (not part of what role B reads)

- Free: the 1 Dec deliveries hold both B3 and B1 runs for every item of all three sets (cd 68 bundles, 34 B3 and 34 B1, DECISIONS line 10912; st_a 46 bundles, 23 and 23, line 10913; st_b 30 and 30, R3), plus both cloud groups per set. No new run, no spend. If role B finds an item without a saved run, step 4 holds that set back and the hand-back says which; a rerun would then be costed and not planned before attempt 4.
- Conflict, flagged for the operator: G-20261201-0907 (Seckin, DECISIONS line 10918) says the beta traces may be used only to diagnose causes, no beta score is recomputed and the beta results stay unchanged in every report. G-20261202-1352 (later, supervisor on Seckin's rule 20 and his 11:56 decision) asks for this re-scoring. This draft follows the later instruction, keeps every 1 Dec figure unchanged as the old result, and labels all new rows post hoc. BETA_PREREG section 13 also closed the sets after look 1; this is a second scoring pass of the same saved replies, not a new look at new data. Start only if the operator confirms the later instruction outranks G-0907.
- Rule 21 budgeted rows skipped: no rows capture exists for the beta readings; building one is a separate, non-cheap step.
- Config check (laptop, git show): the contradoc_val34, scitab_val2c and semtab_b30 entries of config/cloud_reference_sets.json are equal at cf07f9bd and 5f446364. quote_read.py and beta_read_r20.py accept readings cd, st_a and st_b.
- Bundle built from lead tip 5f446364 (contains 5319fe89 beta_read_r20 and 864a63ed quote_read); all hashes above are LF bytes of that commit (git show), as role B checks out with autocrlf off. kmp_run.py source: external/s05/AL1_20261202/score_inputs/kmp_run.py (74b2db86), copied beside the request.
- Superseded: the st_b-only copies placed earlier in `lead_to_B\beta_semtab_r20\` stay (deletion needs a DELETE_APPROVALS line); their start file start_b_beta_semtab_r20.cmd now exits at its first line with "SUPERSEDED", and the uncommitted draft REQUEST_ROLE_B_BETA_SEMTAB_R20.md stays untracked.
