# Causal local arms, the B1 pass: launch steps for the lead (draft, 3 December 2026 00:56 +0300)

Prepared by a lead helper. Nothing staged, launched, started, spent, committed or pushed. Rules:
`docs/loop/stages/CAUSAL_LOCAL_ARMS_PREREG_20261202.md` ("the prereg") with its amendments D-1240 and D-1247
(`docs/loop/stages/drafts/CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md`, FINAL, SHA-256 fbf54ca3..., "the addendum"),
the plan `CAUSAL_PROBE_PLAN.md`, D-1245 (3), D-1247, D-1262. B1 goes now; E and QS wait for the new Shimmer.
No prompt, reply, key or label was opened: role B's hand-back was read from `_handoff\BCAUSAL_DONE.json` and
`_handoff\B_SIZES_CAUSAL.json` (counts and digests); the role folders were checked by existence only.

Paths: M = <USER_HOME>\local\shimmer-deployment (light_run runs from here); L = M\external\s05\CAUSAL_B1_LIGHT
(new); OUT = M\output\light_runs\CAUSAL_B1; LOGS = M\output\light_runs\CAUSAL_B1_logs;
ST = <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CAUSAL_B1\staged (role B's staging hand-back, as AL1's
`al1_staged_b1j1`). Every time below comes from Get-Date in the same command.

## 1. What runs

| | Value |
|---|---|
| Arm | B1 alone: the bare model on the B1 prompt form (`b1_prompt.json` as `bare_model.py` renders it), one call per question; `--arms B1 --component "causal bare arm B1 ahead of the Shimmer arm, D-1245; the system arm is the causal engine, see section 4"` (addendum point 7, word for word) |
| Questions | 269, not 294 (D-1262): CLadder 144 (16 per rung 1 and 2 query type, 12 per rung 3 type) and Corr2Cause 125 (25 per class, five classes, no child class). The same ids as the cloud subset. Reported as "144 of 432" and "125 of 250" |
| Prompts source | role B's prompts files in `_xfer\B_to_C\`: `causal_probe_prompts_cladder.json` c70468d4390ce104dbef4b0c8a46e844d17e24a42171305edb0d2de0ab1c06f6 (864 prompts, both forms), `causal_probe_prompts_corr2cause.json` c232ada9b3899c62e3595b98659e18ac921f08cfc599673f2a3fc6a5b191507d (500), and the B1-only subset `causal_cloud_b1_subset.json` 725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02 (269); manifest CAUSAL_MANIFEST.json 7ef8387111a7b808ae13cdc28535cac795ad0db922e6a1424e692b2213d743ad (B_SIZES_CAUSAL.json, BCAUSAL_DONE.json) |
| B1 pass commit | `7eef5b613071e6c2e9a58d33a22da802c99986c4` (section 3) |
| Pin, lock | `M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json` 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3, `M\external\s05\LIGHT_RUN\install.lock` 2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38 (the light path's current pin, as AL1 and ND36) |
| Light path | `tools/loop/light_run.py` fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde, `tools/loop/light_remote.py` 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 (main checkout, equal to the commit's blob); recheck at launch (D-1261 plans a light_run change: a changed blob is recorded in the launch decision) |
| Passes | `L\passes_causal_b1.json`: `[{"name": "causal", "replay": true, "args": ["--paths", "sdpa"]}]` (the plan's `replay_prompts.py run --paths sdpa`; replay_prompts hands a causal prompts file to `causal_probe.run`, one model load per staged item, checkpoint base) |
| Machines | 2 A10 (`--types gpu_1x_a10`), 65 s apart (prereg section 6) |
| Staged items | 6: `cb1_m1a`, `cb1_m1b`, `cb1_m1c` on m1 and `cb1_m2a`, `cb1_m2b`, `cb1_m2c` on m2 (section 4) |
| Purposes | `causal-b1-m1`, `causal-b1-m2` |

## 2. Preconditions (state at 3 Dec 00:56)

| # | Precondition | Source | State |
|---|---|---|---|
| P1 | The prereg FINAL: its TO_FILL slots filled (commit, pin and lock, prompts digests, restriction (staging) script and SHA-256, start file, rows adapter) and its two blind Opus reviews answered (prereg lines 1 to 8, section 8 step 4). The addendum is FINAL, but the prereg header still reads DRAFT | prereg, addendum line 206 | OPEN |
| P2 | The staging tool (prereg section 10 item 2, addendum point 8) built with fixture proofs (neutralised fail, restored pass) for the B1 form | prereg 10.2 | built 3 Dec: `external/s05/CAUSAL_B1/causal_b1_stage.py` 449dca7c..., proof `test_causal_b1_stage.py` 13 of 13 (forms b1 and fields); role B runs it (a request to role B is still to write) |
| P3 | Role B stages the 269 B1 prompts into ST (section 4) and hands back `STAGE_DONE.json` and `staged_digests.json` | AL1 practice | OPEN |
| P4 | The 269 counts recorded as the run's sizes (D-1262 done); the prereg's "294" and "150" read "269" and "125" by the D-1262 decision, named in the forecast line | D-1262 | done |
| P5 | Light path files and pins as section 1 (recheck at launch) | D-1207 practice | confirmed 00:55 |
| P6 | Guard: at most 4 loop machines with these two included (D-1232), spend + caps + overrun under 750 | D-1232, D-1247 | 00:48: spend 708.95, 0 running |
| P7 | Role C's side exists for point 5 of the addendum (section 9) | addendum 5 | OPEN: `shimmer-roles\C` has no `ROLE_C.md` |

## 3. Commit binding

- `--commit 7eef5b613071e6c2e9a58d33a22da802c99986c4` (lead branch, 3 Dec 00:17, on `backup-private/lead/night-20261119`).
  It is the first parent of the merge e7c0b888 that brought the new Shimmer position checks in (D-1258), so it is "the
  last bound commit before any fix merge" that the addendum's point 2 names as the B1 pass commit (and as the
  fallback Shimmer commit). It carries the lane/causal-beta merge (cd99d79b is its ancestor) and all 35 rows of the
  plan's section 9 hold at it (LF digests by `git show`, checked 00:55; also at 7b3f0357, 4e60ecce and f5df0867).
- The fix merge and everything after it to the tip f5df0867 touch only negotiation files, the gate, CLAUDE.md, the
  reference and docs (`git diff --name-only 7eef5b61 f5df0867`: neg_advisor.py, neg_position_block.json,
  neg_position_checks.py, neg_position_checks_checks.py, neg_position_replay.py, verify_session1.py, CLAUDE.md,
  CLAUDE_REFERENCE.md, OPEN_ITEMS.md, DECISIONS.md and three drafts). No file on B1's path. The Shimmer pass's
  commit-diff check (addendum point 3 and 5) starts from 7eef5b61.
- Alternative, if the lead prefers the tip: f5df0867 also holds the 35 rows, but then the B1 pass commit would carry
  the fix merge and the addendum's fallback label "quote-checked Shimmer <B1 pass commit>" would name a commit that
  already holds the new Shimmer code (switched off). Not recommended.
- The prereg's slot "Commit: TO_FILL" is filled with 7eef5b61 for the B1 pass only (addendum point 3), with the pin
  and lock of section 1.

## 4. Staging (unpaid; role B, since the lead never holds the prompts)

The stager (P2) takes, for the B1 form only (addendum point 8):

1. The order source `causal_cloud_b1_subset.json` (725814...; the 269 B1 prompts in its alternating order) and the
   two full files (c70468d4..., c232ada9...): every subset prompt must equal the full file's prompt of the same
   `prompt_id` by `system_sha256`, `user_sha256` and `max_new_tokens`, and every arm must be `b1`; else stop.
2. Deals the 269 in file order by pairs in turn: positions 1 and 2 to m1, 3 and 4 to m2, and so on, so each machine
   holds about half of each set (the subset alternates the two sets): m1 135 prompts (CLadder 72, Corr2Cause 63), m2
   134 (72, 62), if the file alternates as role B's request section 7 says; the stager prints the real counts.
3. Cuts each machine's list into three consecutive parts (m1 45, 45, 45; m2 45, 45, 44) and writes per part a causal
   probe prompts file with the subset's header fields as they are, only those prompts and their items, and
   `prompt_count` set (as role B's `filter_cloud_subset.py` does); each must pass `causal_probe.load_prompts`.
4. Writes ST\<id>\b1\replay_prompts.json (that file), ST\<id>\b1\items.json and ST\<id>\workload\ (the shape
   `light_run.item_list` and `prepare_ordinary_final_run.b1_fields` require: one document under review named by
   `_review_targets.json`, items.json holding the items of that document), and ST\..\staged_digests.json (per item:
   workload files, items.json and replay_prompts.json SHA-256, `prompts_sha256` and `prompt_count`), never reading a
   key. Hand-back to `_handoff\BCAUSAL_B1_STAGED.json`: per item the prompt count and digest, the per-machine counts
   per set, the stager's SHA-256 and the staged_digests.json SHA-256. Counts and digests only.

Why three items per machine: one item of 135 calls (27 to 34 minutes) does not fit the late wait inside the reaper's
end at a hold that keeps two caps under 5.00 USD (section 6); three items of about 45 calls (9 to 11 minutes of calls
each, one model load each) do, and a machine stopped at its run deadline still returns its finished items.

Lead, after the hand-back (laptop, unpaid):
```
mkdir M\external\s05\CAUSAL_B1_LIGHT
```
then write `L\passes_causal_b1.json` with the one line of section 1 and record its SHA-256 (`certutil -hashfile ... SHA256`).

## 5. Dry checks (unpaid, laptop, from M)

```
cd /d M
py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=[r'M\tools\loop',r'M\tools',r'M\scripts']; import light_run as l; c=sys.argv[1]; f,t=l.code_package(c); p=json.load(open(r'M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json','rb')); need=['benchmark/baselines/causal_probe.py','benchmark/baselines/replay_prompts.py','benchmark/baselines/bare_model.py','benchmark/baselines/b1_prompt.json','scripts/causal_engine.py','benchmark/baselines/causal_probe_prompt.json']; print(len(f),'files; missing',[n for n in need if n not in f]); print('decoding',l.decoding_refusal(f,p)); print(l.system_decision('B1',c,None,sys.argv[2]))" 7eef5b613071e6c2e9a58d33a22da802c99986c4 "causal bare arm B1 ahead of the Shimmer arm, D-1245; the system arm is the causal engine, see section 4"
py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=[r'M\tools\loop',r'M\tools',r'M\scripts']; import light_run as l; rows,payload=l.item_list(sys.argv[1], sys.argv[2].split(','), json.load(open(sys.argv[3])), ['B1']); print([(r['id'], r['b1']['replay']['prompt_count']) for r in rows])" ST cb1_m1a,cb1_m1b,cb1_m1c,cb1_m2a,cb1_m2b,cb1_m2c L\passes_causal_b1.json
```
Must print `missing []`, `decoding None`, a component-mode decision, and six items whose prompt counts sum to 269
and equal the hand-back. Any other output stops the pass before spend.

## 6. Guard reading, timing and money (before each launch)

Read only:
```
cd /d M\tools
py -3.12 -X utf8 -c "import sys,time; sys.path[:0]=['.','loop','../scripts']; import loop_budget_guard as g; s,r,c,rows=g.ledger_state(g.reaper_ledgers(), time.time()); L=g.read_spend_limits(); print('spend %.2f running %d caps %.2f ceiling %s max %s' % (s,len(r),c,L.get('remaining_ceiling_usd'),L.get('max_running_machines'))); print([x.get('instance_name') for x in r])"
py -3.12 -X utf8 M\tools\loop\light_run.py status
```
00:48 reading: `spend 708.95 running 0 caps 0.00 ceiling 750.0 max 4` (about 709 spent, as expected).

- Machines: launch m1 only while running loop machines are at most 2 (so the two make at most 4, D-1232; the guard
  refuses the fifth). If the dev36 re-run or another pass holds 3 or 4, wait; D-1255 puts the causal arms first.
- Timing per machine (A10 at 1.29 USD an hour): setup about 490 s, about 135 calls at 12 to 15 s (27 to 34 min), two
  extra model loads; about 38 to 47 minutes remote. Hold 59, run 50, item 15. Guard forecast 59/60 x 1.29 x 1.3 =
  1.649; cap 1.5 x forecast = 2.474 (59 x 0.041925). Reaper end about 1.95 x 59 - 10 = 105 min after launch;
  light_run's longest follow 12 + 50 + (2 x 15 + 5) + 4 = 101 min, inside it.
- Money: two caps 4.95 USD, at or under the step cap 5.00 (addendum point 7); expected 1.9 to 2.4 USD. Rule:
  spend + running caps + 4.95 + 0.1505 x (running machines + 2) stays under 750; at 00:48: 708.95 + 4.95 + 0.30 =
  714.20. Under the 50 USD step pre-approval (D-1127). Not tied to role R's API spend (separate store).

Forecast line for DECISIONS before the launch (the lead fills the brackets):
"Forecast (causal local arms, B1 pass, D-1247): 269 B1 prompts (CLadder 144, Corr2Cause 125; D-1262) at 7eef5b61,
staged [staged_digests sha], passes [sha], 2 A10 (m1 [n] prompts in 3 items, m2 [n] in 3 items), hold 59, run 50,
item 15: guard forecast 3.30, caps 4.95 (cap 5.00), expected 1.9 to 2.4; guard [time]: spend [s], running [n] (caps
[c]), against 750: fits; light_run.py [blob], light_remote.py [blob]; component text as section 1; T0 = m1's launch
time; read time T0 + 120 minutes, never moved; later line (rule 13)."

## 7. The launches (paid; each in the background with its own log)

```
cd /d M
if not exist output\light_runs\CAUSAL_B1_logs mkdir output\light_runs\CAUSAL_B1_logs
py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 7eef5b613071e6c2e9a58d33a22da802c99986c4 --pin external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock external\s05\LIGHT_RUN\install.lock --staged <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CAUSAL_B1\staged --items cb1_m1a,cb1_m1b,cb1_m1c --arms B1 --component "causal bare arm B1 ahead of the Shimmer arm, D-1245; the system arm is the causal engine, see section 4" --b1-passes external\s05\CAUSAL_B1_LIGHT\passes_causal_b1.json --purpose causal-b1-m1 --types gpu_1x_a10 --hold-minutes 59 --run-minutes 50 --item-minutes 15 --out output\light_runs\CAUSAL_B1 > output\light_runs\CAUSAL_B1_logs\m1.log 2>&1
```
65 s after m1's `launch_intent` line, the same with `--items cb1_m2a,cb1_m2b,cb1_m2c --purpose causal-b1-m2` and
`> output\light_runs\CAUSAL_B1_logs\m2.log 2>&1`. Run each in the background (memory: no foreground waits); the
component text holds a comma and a semicolon, so start them from a start file or PowerShell with the string quoted
whole, never through an unquoted cmd line. Record at launch: T0 (clock), machine names, `forecast_usd`, `cap_usd`,
`deadline_epoch` from `%LOCALAPPDATA%\shimmer_light\<name>\state.json`, the guard reading.

What each prints: `stage <name> at <n> s` lines, then one JSON summary with `remote_exit` 0 and
`machine.instance_type` gpu_1x_a10; exit 0. While waiting: machine state and finished-item counts only. No retry of
an item or a machine before the read time; a machine that never started gets one relaunch (rule 27, 60 s later,
never another type).

Fetch fallback (memory: a "transport step passed its deadline" usually left the job running), at launch + 95 minutes
if the summary has not come back:
```
py -3.12 -X utf8 M\tools\loop\light_run.py fetch --name <machine name> --out <OUT\light-...> --wait-minutes 15
```

## 8. Read time

At T0 + 120 minutes, or both exit lines if earlier: one snapshot of OUT, nothing added after. Items not finished at
the read time are read on their own later line (rule 13). Result line: per machine remote_exit, items at exit 0 with
integrity passed (of 3), billed minutes and USD from the ledger, termination confirmed. No B1 figure is computed or
read (addendum point 6: B1 stays unscored until the Shimmer pass is in).

## 9. The B1 replies' SHA-256 for role C (addendum point 5)

The addendum asks role C to record "the SHA-256 of the B1 pass's replies file" before the Shimmer pass, and the
composition step to refuse any other. The light path leaves six replay pass folders (one per item, each with
`replay_measurement.json` and `audit\model_replies\`), not one file, so this draft proposes, for the lead's
decision, that the "replies file" is the sorted digest list of every file under each run folder's `results/` tree
(updated 3 Dec: run-folder files outside `results/`, such as `light_run_summary.json` that `fetch` may rewrite, are
left out; plan.json's SHA-256 is recorded beside the list):

1. Lead, at the read time, hash only (`M\external\s05\CAUSAL_B1\causal_b1_replies_digest.py`, SHA-256
   477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38, the reviewed successor of the scratchpad draft
   bc0500e8...; proof `test_causal_b1_replies_digest.py` 10 of 10):
   ```
   py -3.12 -I M\external\s05\CAUSAL_B1\causal_b1_replies_digest.py --run m1=<OUT\m1 run folder> --run m2=<OUT\m2 run folder> --out-list M\external\s05\CAUSAL_B1_LIGHT\B1_REPLIES_DIGESTS.txt --out-manifest M\external\s05\CAUSAL_B1_LIGHT\CAUSAL_B1_RUNS_MANIFEST.json
   ```
   It writes one line per file (`<machine>/results/<path>\t<SHA-256>\t<bytes>`, sorted, LF) and prints the list's SHA-256,
   the reply-records sub-list's SHA-256 and the file counts. No file is opened for its content.
2. The lead records in DECISIONS (Result line): `list_sha256` (the B1 replies digest), `reply_records_list_sha256`,
   the manifest SHA-256 and the counts.
3. The lead copies each run folder's `light_run_summary.json`, `plan.json` and `results\` unopened, plus ST's six
   `b1\replay_prompts.json` and `staged_digests.json` (role C's `judge` needs each item's own prompts file, since it
   refuses a pass whose `prompts_sha256` is not that file's), to
   `<USER_HOME>\local\shimmer-roles\_xfer\R_to_C\causal_b1_local\<m1|m2>\<run id>\` (the plan's section 8 step 5
   destination for local outputs), with the list and manifest beside them.
4. Role C (a request to be written; P7) recomputes the list on its own copy with the same script, writes
   `_handoff\CCAUSAL_B1_REPLIES.json` (list SHA-256, reply-records SHA-256, counts, time) and confirms equality with
   the lead's value, before the Shimmer pass is launched. The Shimmer pass's launch decision cites it; the
   composition step (prereg build list item 3, the rows adapter) refuses a B1 replies set whose recomputed list
   SHA-256 differs; role C checks it again at scoring.

## 10. Values not found

- The prereg is still DRAFT: TO_FILL slots and the two blind Opus reviews are open (P1). D-1247 says B1 "goes now",
  but the prereg's section 8 step 4 asks FINAL before any launch; the lead decides whether D-1247 suffices.
- The staging tool and its fixture proof do not exist (P2); hence no staged items, staged_digests.json SHA-256,
  passes SHA-256, per-machine counts or item ids beyond the names proposed here.
- The rows adapter (prereg 10.3) and the "replies file" definition (section 9 proposes one).
- Role C's rules file and folder (`shimmer-roles\C\ROLE_C.md` absent) and a role C request for point 5.
- Measured seconds per call for short CLadder prompts (12 to 15 s is the plan's long-prompt figure) and the model
  load time per staged item.
- The start file name for this pass (prereg slot `start_causal_local.cmd`; a separate `start_causal_b1_launch.cmd`
  is suggested by the addendum's "its own start file"); not written.
