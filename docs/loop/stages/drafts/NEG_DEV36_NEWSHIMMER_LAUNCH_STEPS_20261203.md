# Negotiation dev36 re-run with the new Shimmer: lead launch steps (draft, 3 December 2026 00:20 +0300)

For the lead. Nothing here is launched, requested, built, staged or started; these are the ordered steps the lead
runs. Rules: docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_PREREG_20261203.md ("the prereg", sections by number).
Tool facts were read on 3 Dec 00:17 to 00:30: tools/loop/light_run.py at the lead tip 7eef5b61 (blob SHA-256
fd87235d..., `run` flags, `code_package`, `decoding_refusal`, `item_list`), the guard (read only), commit 18e44164
(neg_advisor.py build and run, tools/neg_position_replay.py), attempt 3's launch folder and run records (plan,
summary, status, exit codes and seconds only), and the attempt 4 steps file NEG_ATT4_LAUNCH_STEPS_20261202.md for the
command form. No item, prompt, reply, key, label or score was opened.

Paths: M = <USER_HOME>\local\shimmer-deployment (the main checkout; light_run runs from here, as D-1207);
WT = <USER_HOME>\local\shimmer-nd36-tip (a clean detached worktree at the tip, outside M, no links into M);
L = M\external\s05\NEG_DEV36_NEWSHIMMER_LIGHT (the new launch folder); A3 = M\external\s05\NEG_ATT3_LIGHT;
OUT = M\output\light_runs\ND36; LOGS = M\output\light_runs\ND36_logs; X = <USER_HOME>\local\shimmer_nd36_work
(outside the repository: neg_position_replay refuses an output inside it). TIP = 814ce7f8, the att3-position-checks
tip fixed by D-1258 (its full hash written in the launch decision). Revised 3 Dec after two Opus checks (APPROVE WITH
FIXES). Every time below comes from Get-Date in the same command.

## 1. Preconditions (state at 3 Dec 00:30)

| # | Precondition | Source | State |
|---|---|---|---|
| P1 | TIP fixed at 814ce7f8; the replay of step 3 at TIP recorded; two Opus approve the replay counts and the merge | D-1249 (3), D-1254, D-1258 | TIP fixed (D-1258); replay counts and approvals OPEN unless D-1258 records them |
| P2 | Prereg FINAL: TIP written in; two Opus checks of the prereg and the scorer code approve; SHA-256 recorded in DECISIONS.md under a decision id with TIP, the `--component` text and the light_run pins | prereg header, D-1251 | OPEN |
| P3 | Builder for this re-run: nd36_build.py in L, nat3_build.py (A3) with only these changes: --expect-head TIP, groups system_advice alone, `--config` the variant, chunks d01 to d09 of 4 (ids by SHA-256 of the id, consecutive), no cloud files, config_sha256 must differ from attempt 3's 3a0bef3b... and equal the builder's from TIP's variant; outputs ND36_dNN_prompts.json, ND36_all_prompts.json, ND36_HANDBACK.json (counts, digests, token sum and maximum against 24,000), ND36_DONE.json; fixture proof | prereg 4 | OPEN: not written |
| P4 | Stager: nd36_stage.py in L, nat3_stage.py with CHUNKS d01 to d09, CHUNK_ITEMS 4 each, groups ['system_advice'], prompt_count = items x 1, schema nd36-staged-v1, prereg = this re-run's; light_run's own item_list reading equal; fixture proof | prereg 8 | OPEN: not written |
| P5 | Role S build request (REQUEST_ROLE_S_ND36_BUILD), the TIP code delivered as a verified git bundle in _xfer\lead_to_S (memory: role request commit delivery), started through role_starter | attempt 3 and 4 practice | OPEN |
| P6 | Scorer: neg_side_measures.py `dev36` mode or a wrapper (new Shimmer from the new answers, B1 and attempt 3 Shimmer from A3's stored answers of smoke and c3 to c6, the cloud from attempt 3's two parts), `--role primary`, P26, A36, U10, the extra-calls line; the M4, M10, RL wrapper over nat2_score.py 7a72817d; fixture proofs; two Opus checks | prereg 6, D-1251 | OPEN: not built |
| P7 | Retries come back through the light path: the pass writes retries under <pass>\position_retries; light_remote packs the whole `evidence` folder, but whether the runner's collection carries that sub-folder is not shown by any record. Proven by the d01 check (prereg 8 (ii)); a fixture proof before d01 is better if the builder of P6 can make one | neg_advisor.run at 18e44164, light_remote.py pack | OPEN: unproven |
| P8 | light_run.py and light_remote.py at their blobs: fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde and 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 (lead tip 7eef5b61); recheck at launch, a changed blob refuses until re-pinned in the launch decision | D-1207 practice | Confirmed 00:17; recheck |
| P9 | Pin and install lock as attempt 3: M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json 56eedc874654d6bc..., install.lock 2e5853276563fd25...; passes file A3\passes_ndev36.json 405b1b1e79607ac6... copied to L byte for byte | attempt 3 A1 | Confirmed 00:17 |
| P10 | Spend and machines read at each launch (section 6) | prereg 9, D-1232, D-1255 | 00:17: spend 708.54, 1 running (causal bcheck, cap 2.52), ceiling 750, max 4 |
| P11 | D-1255 order: the causal remaining arms are placed first; the live session last | D-1255 (1) | Lead's order; check before d01 |

## 2. Make the tip worktree and check it (unpaid, laptop, a few minutes)

```
git -C M worktree add --detach <USER_HOME>\local\shimmer-nd36-tip TIP
git -C WT rev-parse HEAD                          -> TIP
git -C WT status --porcelain                      -> nothing
git -C WT merge-base --is-ancestor 02269d723c25aa6bfee386dc0cf7e1257cefe332 TIP   -> exit 0
git -C WT diff --stat 02269d72 TIP                -> exactly the seven files of prereg section 2
```
DECISIONS D-1259: the seventh changed file, scripts/verify_session1.py (gate checks
838 and 839 only), is allowed in this check; any other file stops the re-run until a dated addendum.
```
certutil -hashfile WT\benchmark\baselines\neg_advisor_prompt_att3base_position_checks.json SHA256
certutil -hashfile WT\benchmark\baselines\neg_position_checks.py SHA256
certutil -hashfile WT\benchmark\baselines\neg_position_block.json SHA256
certutil -hashfile WT\benchmark\baselines\neg_advisor.py SHA256
```
Record the four hashes in the launch decision. The worktree is removed later only through tools/loop/safe_delete.py
(DELETE-SAFE-A), never `git worktree remove --force`.

Standalone checks at TIP (PowerShell; torch needs the OpenMP flag on this laptop):
```
$env:KMP_DUPLICATE_LIB_OK='TRUE'; py -3.12 -X utf8 WT\tools\neg_position_checks_checks.py
```
Must end with every check PASS and 12 neutralisations at 814ce7f8 (6 at 18e44164); the check count goes in the
decision.

## 3. The dry read: tools/neg_position_replay.py on attempt 3's saved answers (unpaid, counts only)

Runs the position checks of TIP over attempt 3's 26 saved answers with no model; each retry the runner would ask is
counted as "would retry" and nothing comes back. Prints and writes counts only (no text, label, item id or score).
The lead reads only the printed totals.

```
New-Item -ItemType Directory -Force X
$env:KMP_DUPLICATE_LIB_OK='TRUE'; py -3.12 -X utf8 WT\tools\neg_position_replay.py --root A3 --chunks smoke,c3,c4,c5,c6 --group system_advice --out X\ND36_replay_system_advice.json
$env:KMP_DUPLICATE_LIB_OK='TRUE'; py -3.12 -X utf8 WT\tools\neg_position_replay.py --root A3 --chunks smoke,c3,c4,c5,c6 --group b1 --out X\ND36_replay_b1.json
```
Exit 0 written; 2 refused (a pass not of its prompts file, an audit prompt not the rendering of its reply, an output
inside the repository). Expected base (D-1254, at 0d486c55): system_advice answers 26, proposals 158, entries before
143. Record in DECISIONS.md: both files' SHA-256, the totals, `answers_changed_by_rule`, `would_retry_json_answers`,
`would_retry_unsupported_answers` and `_entries`, beside D-1254's figures; any change against D-1254 is explained by
the TIP diff before the two Opus approve (P1). The would-retry counts also size the retry load (section 5).

## 4. Build and stage (unpaid)

1. Role S build (P3, P5). In role S's folder, at the delivered TIP tree, the builder runs per chunk exactly:
   ```
   py -3.12 -X utf8 <TIP tree>\benchmark\baselines\neg_advisor.py build --set <role S work>\sets\dNN --form advice ^
     --groups system_advice ^
     --config <TIP tree>\benchmark\baselines\neg_advisor_prompt_att3base_position_checks.json ^
     --out <role S out>\ND36_dNN_prompts.json
   ```
   for d01 to d09 (and `all` on the dev36 set folder), each chunk's set folder built from attempt 3's dev36 builds
   byte for byte as nat3_build.py does. The builder's own loader checks one system_advice advice prompt per item, the
   audit flag on, no stance context, one config digest, and `check_switch` passes with position_checks on. Hand-back
   line: `ND36 built: 36 items (abd61cf1...), chunks d01 4 ... d09 4, tokens sum S max X, handback H`. Required:
   36-item digest abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff, every chunk 4 items, maximum at or
   under 24,000 (so at most 28,096 of the producer's 32,768 positions with the 4,096 allowance), config_sha256 not
   3a0bef3b.... Record these values in DECISIONS.md.
2. Stage (lead, laptop, no launch; P4):
   ```
   py -3.12 -X utf8 L\nd36_stage.py --handback <S_to_lead>\ND36\ND36_HANDBACK.json --staged L\staged ^
     --expect-ids-sha256 abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff --passes L\passes_ndev36.json
   ```
   Must print 9 staged items (d01 to d09, 4 prompts each) and exit 0; it calls light_run.item_list(staged, ids,
   passes, ['B1']) and holds each declaration's prompts_sha256 and prompt_count to the hand-back. Record the
   staged_digests.json SHA-256 and the passes digest.
3. Code package and system decision, unpaid, no launch (from M, so light_run's git calls read M's object store):
   ```
   cd /d M
   py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=[r'M\tools\loop',r'M\tools',r'M\scripts']; import light_run as l; f,t=l.code_package(sys.argv[1]); p=json.load(open(r'M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json','rb')); need=['benchmark/baselines/neg_position_checks.py','benchmark/baselines/neg_position_block.json','benchmark/baselines/neg_advisor_prompt_att3base_position_checks.json','benchmark/baselines/neg_advisor.py']; print(len(f),'files; missing',[n for n in need if n not in f]); print('decoding',l.decoding_refusal(f,p)); print(l.system_decision('B1',sys.argv[1],None,'dev36 new Shimmer re-run (D-1249)'))" TIP
   ```
   Must print `missing []`, `decoding None` and a component-mode decision. (benchmark/baselines/ is an archive extra
   of prepare_ordinary_final_run, so the new modules travel.) Any other output stops the re-run before spend.

## 5. Chunking and timing (prereg sections 8 and 9)

- Chunks: d01 to d09, 4 items each, the 36 ids ordered by the SHA-256 of the id (attempt 3's order), consecutive.
  Attempt 3 used 7 chunks of 4 to 6 with both groups on one machine; here one staged light item per chunk.
- Why not 9 items on 4 machines: attempt 3 measured, per item, about 233 s for Shimmer and its audit (c5, slowest,
  2,096 s for 6 items with B1), set-up about 5 minutes (weights 193 s, env 96 s, c3 status.json). The retries add up
  to one more advice call and its re-audits per answer, and two more model loads a machine: about 20 to 22 minutes
  expected and about 33 at worst for 4 items. 9 items would need about 45 to 75 minutes of run, which does not fit
  hold 60: at hold 60 the reaper ends a machine about 1.95 x 60 - 10 = 107 minutes after launch, and light_run follows
  it for 12 + RUN + (2N + 5) + 4 minutes, so RUN + 2N must stay at or under 86 (84 used: a 105-minute follow, 2
  minutes inside the reaper's end; hold 59 would leave about 3 seconds). With one staged item, RUN = N + about
  6: item limit N = 26, run window RUN = 32 (32 + 52 = 84). 4 items fit that expected; a worst-case chunk could hit
  26, which is why d01's measured seconds decide whether the rest launch as planned (prereg 8 (iv): over 20 minutes,
  stop and re-size by decision).
- Launches: d01 alone first (the mechanical check), then d02 to d09 as slots allow, plus at most one relaunch: at most
  10 launches at hold 60, cap 60 x 0.0419 = 2.514 each, worst case 25.14 USD (D-1255's 25.1 is this figure rounded in
  its table); spend 708.38 plus the causal check's cap plus 25.14 is about 735 at worst, more than 3 USD under 750.
- Read time R = L + 105 minutes (L = the last chunk's planned launch). Fetch fallback per machine = its launch + 5 +
  32 + 57 + 1 = launch + 95 minutes.

## 6. Guard reading and the 4-machine limit (before every launch)

Read only, from M\tools:
```
cd /d M\tools
py -3.12 -X utf8 -c "import sys,time; sys.path[:0]=['.','loop','../scripts']; import loop_budget_guard as g; s,r,c,rows=g.ledger_state(g.reaper_ledgers(), time.time()); L=g.read_spend_limits(); print('spend %.2f running %d caps %.2f ceiling %s max %s' % (s,len(r),c,L.get('remaining_ceiling_usd'),L.get('max_running_machines'))); print([x.get('instance_name') for x in r])"
py -3.12 -X utf8 M\tools\loop\light_run.py status
```
(00:17 reading: `spend 708.54 running 1 caps 2.52 ceiling 750.0 max 4`, the running one
`shimmer-loop-suite-causal-bcheck-20261202t211011`.)

Rules, applied by the lead before each launch, with the guard as the backstop (it refuses the fifth machine, D-1232,
counting the ledgers and the provider listing once each):

1. slots = min(3 minus this re-run's running machines, 4 minus every running loop machine, this re-run's included).
   Launch only while slots >= 1. Waves of at most 3 A10 machines at once (rule 27) and at most 4 loop machines in
   total (D-1232): with the causal bcheck still up, at most 3 of ours; if two other loop machines run (for example a
   causal pass of D-1247, 2 A10), at most 2; if 4 run, wait.
2. Money: spend + running caps + 2.514 + the overrun reserve (0.1505 per running machine plus one) stays under 750;
   and, under D-1255's order, the causal remaining arms' caps are kept free when they have not yet launched.
3. Launches 60 s apart (rule 27; HTTP 429 lesson). A refused A10 start: one retry after 60 s (this is the one
   relaunch); never another machine type.
4. A machine ends at its run's end (no `--keep-warm`); a slot frees when the guard's ledger shows it terminated.
5. If another loop launch is placed while ours run, it counts in the same 4; whoever launches second waits.

## 7. The launches (paid; gpu_1x_a10; each in the background with its own log)

Before d01: P1 to P11 closed; the launch decision in DECISIONS.md (TIP, the prereg SHA-256, the four TIP file hashes,
the staged_digests and passes digests, the dry-read counts, the guard reading with its time, T0 planned, the
`--component` text, the light_run pins). Then, for d01, from M:

```
cd /d M
py -3.12 -X utf8 -u tools\loop\light_run.py run --commit TIP ^
  --pin M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock M\external\s05\LIGHT_RUN\install.lock ^
  --staged L\staged --items d01 --arms B1 ^
  --component "dev36 new Shimmer re-run: system_advice and its audit in the replay pass; B1 and cloud reused from attempt 3 (D-1249)" ^
  --b1-passes L\passes_ndev36.json --purpose nd36-d01 --types gpu_1x_a10 ^
  --hold-minutes 60 --run-minutes 32 --item-minutes 26 --out OUT > LOGS\d01.log 2>&1
```
(`--arms B1` because the negotiation form rides the replay pass, the light path's B1 slot; the arm is the prompt's
group. Under the declared quote_checked system a one-arm run needs `--component`.) What it prints: `stage <name> at
<n> s` lines, then one JSON summary with `remote_exit` 0 and `machine.instance_type` gpu_1x_a10; exit 0. Record at
launch: T0 (clock), machine name, `forecast_usd`, `cap_usd`, `deadline_epoch` from
%LOCALAPPDATA%\shimmer_light\<name>\state.json, the guard's figures, the run folder.

d01 check (prereg 8), before any other launch: (i) summary `remote_exit` 0, results\run_results.json exit 0 and
integrity passed; (ii) role S runs `neg_advisor.py answers --prompts ND36_d01_prompts.json --run <d01 pass> --out
<answers>` at TIP and reports only its exit code and the retry counts (it refuses when a retry the pass asked is
missing: this proves P7); (iii) provenance strings equal attempt 3 A5 (b) to (d); (iv) the run stage seconds from
results\status.json. One DECISIONS.md line with the four, the planned launch times of d02 to d09 and R as clock times.
No coverage, stance or measure is read.

d02 to d09: the same command with `--items dNN --purpose nd36-dNN > LOGS\dNN.log 2>&1`, in their fixed order, as
section 6 gives slots. Example with 3 slots and machines ending about 45 to 60 minutes after launch: d02 to d04
together, d05 to d07 as they end, then d08 and d09. Record each launch as
d01. Never more than 3 of ours up at once, whatever the slots. While waiting: machine state and finished-item counts
only.

Fetch fallback, at each machine's launch + 95 minutes if its summary has not come back:
```
py -3.12 -X utf8 M\tools\loop\light_run.py fetch --name <machine name> --out <OUT\light-...> --wait-minutes 15
```
A machine that did not start (attempt 3's c1 and c2 ended so): one relaunch of that chunk, the tenth launch. A second
failure: its 4 items count not answered (rule 20) and are named by chunk in the report.

## 8. Read time and scoring request (unpaid)

At R: one fetch snapshot of OUT, nothing added after; record its manifest SHA-256 and the time in DECISIONS.md. Then
place REQUEST_ROLE_S_ND36_SCORE: role S runs `neg_advisor.py answers` at TIP per chunk, then the P6 scorer
(`--role primary`, the 36-item digest, the snapshot manifest, the attempt 3 B1, Shimmer and cloud answers held to
their prompts digests, nat4_m1sym.py 0188c4df..., neg_side_measures.py at the hash the decision names, seed 20261113)
and hands back counts and figures only: per arm and set (P26, A36, U10) measures a to g, M1-raw labelled asymmetric,
M4, M10 and RL raw labelled as prediction, the D-950 lines, coverage, the extra-calls line, and the bar verdicts of
prereg section 7. Items after the snapshot go on the "after the read time" line. The lead reads only that hand-back.

## 9. What blocks a launch tonight (3 Dec)

1. TIP is fixed at 814ce7f8 (D-1258); its replay counts and two Opus approvals, if not yet recorded (P1).
2. P3, P4 and P6 are not written: the system_advice-only builder and stager, and the dev36 scorer; P6 also needs its
   two Opus checks with the prereg (D-1251).
3. P7 is unproven until d01 (or a fixture) shows position_retries coming back.
4. D-1255 order: the causal remaining arms come first; at 00:17 one causal machine was up, so at most 3 slots now.
Money is not a block: about 38.9 USD left at 00:17 against the 25.14 worst case.
