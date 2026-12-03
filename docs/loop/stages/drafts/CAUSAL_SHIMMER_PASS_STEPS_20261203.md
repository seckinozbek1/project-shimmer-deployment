# Causal local arms, the Shimmer pass (E, then QS in Python): what remains and the launch steps (draft, 3 December 2026 09:45 +0300)

Read-only planning helper for the lead. Nothing staged, placed, started, launched, spent, tagged or committed. No
prompt, reply, key or label was opened; role folders were checked by existence only; output/ was listed by folder
name only. Sources: DECISIONS D-1245, D-1247, D-1249, D-1255, D-1258, D-1262, D-1265, D-1269, D-1271, D-1276,
D-1277, D-1280, D-1282, D-1288 and the result lines of 02:12 and 02:13 (DECISIONS.md lines 11206, 11216, 11227,
11232, 11234, 11249, 11251, 11268 to 11275, 11297 to 11299); the prereg
`docs/loop/stages/CAUSAL_LOCAL_ARMS_PREREG_20261202.md` ("the prereg"); its amendment
`docs/loop/stages/drafts/CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md` (FINAL, fbf54ca3..., "the addendum");
`CAUSAL_B1_PASS_LAUNCH_STEPS_20261203.md` ("the B1 steps"); `CAUSAL_ROLE_R_SETUP_GAPS_20261203.md`;
`CAUSAL_CLOUD_R_PLACE_STEPS_20261203.md`; `REQUEST_ROLE_R_CAUSAL_CLOUD.md`; `CAUSAL_PROBE_PLAN.md` section 9;
`CAUSAL_PROBE_ROLE_C.md`; `tools/loop/light_run.py` argparse (lines 1123 to 1144);
`external/s05/CAUSAL_B1/causal_b1_stage.py` argparse (lines 315 to 332); `external/s05/CAUSAL_B1_LIGHT/`.

Paths: M = <USER_HOME>\local\shimmer-deployment; RR = <USER_HOME>\local\shimmer-roles;
OUTB = M\output\light_runs\CAUSAL_B1; OUTS = M\output\light_runs\CAUSAL_SHIMMER (new);
LS = M\external\s05\CAUSAL_SHIMMER_LIGHT (new); STS = RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\staged (new).

## 1. What the causal Shimmer pass is

| | Value | Source |
|---|---|---|
| Arm run on the machine | E only: the fields prompt form (`causal_probe_prompt.json` `fields`), one call per question; the answer is computed later by `scripts/causal_engine.py` through `causal_probe.py judge` (role C) | addendum section 1 table, row E; prereg section 4 |
| Arm composed afterwards | QS, "new Shimmer 35ecbe91": no model call; `scripts/shimmer_system.py` `compose_rows` over `quote_read.build_quote_arm` (dab9b6f4) with `causal_quote_gate.py` (d60de2f8), reading E and the B1 pass's own replies | addendum section 1; prereg section 4 lines 80 to 83 |
| B3 | none. The prereg says: "the pipeline has no causal step, so B3 on a causal question is a document review, not the engine" and every table carries "system arm: causal engine; pipeline not run on these sets" (prereg lines 85 to 89). No B3 staging is needed | prereg section 4 |
| Staging | a new staging of the fields form is needed; the B1 staging (`RR\_xfer\B_to_lead_dev\CAUSAL_B1\staged`, items cb1_m1a to cb1_m2c, staged_digests 888d0183) holds the B1 form only and cannot be reused. Addendum point 8: "stages one prompt form per pass (B1 only for the B1 pass, fields only for the Shimmer pass, both when B1 runs again)". Prereg line 64: "b1 for the B1 pass, fields for the Shimmer pass" | addendum point 8; prereg section 3 |
| Items | 269 questions, the same ids as the B1 pass and the cloud subset: CLadder 144 of 432, Corr2Cause 125 of 250 (D-1262; the prereg's 294 reads 269) | prereg note D-1262 lines 236 to 245 |
| Commit | `35ecbe911bae93f576e1f5553f4d3343c1e661e1` (the D-1277 merge, D-1282), as the lead decided after D-1277. Not yet written in any DECISIONS line or prereg note as the causal Shimmer pass commit (grep of "35ecbe91" in DECISIONS: lines 11275, 11276, 11283 only, all ContraDoc) | D-1282; open item O1 below |
| Light run form | `--arms B1 --component "<reason>"` (the fields prompts ride the B1 replay pass, as the B1 pass did); addendum point 7: "the Shimmer pass the same with 'causal Shimmer arm E, new Shimmer <commit>, D-1245'" | addendum point 7 |
| Passes file | same content as the B1 pass: `[{"name": "causal", "replay": true, "args": ["--paths", "sdpa"]}]`, the copy at `external/s05/CAUSAL_B1_LIGHT/passes_causal_b1.json` hashes 20975088bdb334303d3a67f77ccfa04383782cb71a76067f44d7d464fb5894c2 (checked 09:40). The fields staging writes its own passes file (the stager's `--passes`); the lead holds it to the same SHA-256 | prereg slot list line 258; D-1269 |
| Machines | 2 A10, 65 s apart, 3 staged items each (about 45 questions an item) | addendum point 7; D-1262 note |
| Cap | 2 x 2.474 = 4.95 USD at hold 59, step cap 5.00 | addendum point 7; prereg line 244 |

Checked now (09:40, read-only, `git show` and LF-folded SHA-256):

- 35ecbe91 is a descendant of the B1 pass commit 7eef5b61 (`git merge-base --is-ancestor`), holds the fix merge
  e7c0b888 (D-1258), and is on backup-private (lead/night-20261119, lane/lead-tip). No tag points at it.
- All 35 rows of the plan's section 9 table hold at both 7eef5b61 and 35ecbe91 (0 differ). The nine path pins of
  the prereg slot list (causal_probe 51f4a3d2, replay_prompts 4bd507c3, bare_model 98bf35e6, b1_prompt 1ae97a76,
  causal_probe_prompt 459e16e1, causal_engine 0643ceab, quote_read dab9b6f4, causal_quote_gate d60de2f8,
  budgeted_score a668d50f) and scripts/shimmer_system.py d18bb6c3, config/shimmer_system.json dc83e722 are the same
  at both commits and in the working tree. So quote_read.py and causal_quote_gate.py did not change: the further
  addendum of addendum point 3 is NOT needed, and "the fix does not touch the causal path" (addendum point 3).
- `git diff --name-only 7eef5b61 35ecbe91` outside docs/: the negotiation fix files, the D-1277 ContraDoc files
  (sentence_split, passage_pairs, pair_judge, choice_read, choice_decision, agent_wrapper, coverage_check and
  others), verify_session1.py, prepare_cloud_run.py and tools/loop/light_run.py. light_run.py is a7c40f85 at
  35ecbe91 and in the working tree, the same blob the B1 pass launched with (D-1269 forecast line); light_remote.py
  749f25de unchanged; pin 56eedc87 and install.lock 2e585327 unchanged. So every pre-launch condition of addendum
  point 5 that can be checked before the pass holds; the resolved model and checkpoint equality can only be read
  from the two passes' factor records after this pass.
- Role B already holds 35ecbe91's objects: the CDFRESH_N41_STAGE bundle `lead_31c856c3.bundle` (head 31c856c3,
  D-1283 launch line at DECISIONS line 11283) has 35ecbe91 as an ancestor (checked). A new bundle is not required;
  a role B worktree at 35ecbe91 can be made from that bundle.

## 2. Open prerequisites, in order of the critical path

| # | Prerequisite | Evidence | Kind |
|---|---|---|---|
| O1 | The trigger decision (addendum point 2): a DECISIONS entry with its own id recording (a) the fix at a named commit (position checks, D-1258, merged e7c0b888; plus D-1277 at 35ecbe91), (b) the D-1249 unpaid check passed (D-1258: fixture tests, replay counts, two Opus), (c) the new frozen commit 35ecbe91, tagged by the lead, with the section 9 rows and section 4 pins re-hashed and listed unchanged, and the sentence "the fix does not touch the causal path". Not written: no such line in DECISIONS; no tag on 35ecbe91 | addendum lines 49 to 54, 66 to 74; D-1272 Opus check 2 asks the same: "the causal Shimmer pass names its commit and that D-1277 does not touch its path" (DECISIONS line 11272) | unpaid laptop, lead |
| O2 | The plan's dated re-pin note in section 9 at 35ecbe91 (35 rows, all unchanged) and a dated prereg note naming the Shimmer pass commit 35ecbe91, its staging digests, passes SHA-256, component text and start file. The prereg slot list only says the Shimmer commit "is named at its own launch" | addendum point 3 (lines 67 to 74), section 2c; prereg lines 37 to 39 | unpaid laptop, lead (one Opus check of the note, by lead practice; not required by the addendum since quote_read and causal_quote_gate did not change) |
| O3 | Fields-form staging by role B (stager `--form fields`, new prefix, 269 fields prompts in 6 items, hand-back with per-item counts and digests, staged_digests SHA-256). Not done: only `CAUSAL_B1\staged` exists (cb1_* items) | addendum point 8; `causal_b1_stage.py` line 14 and 55 (`--form b1|fields|both`); listing of `B_to_lead_dev\CAUSAL_B1\staged` | role B session, unpaid |
| O4 | Role C set-up: `RR\C\ROLE_C.md` and `RR\C\role_settings_C.json` absent (checked 09:41), no role C start file in `docs/loop/private/role_starts` (only the superseded `start_c_ncloud.cmd`), no `_xfer\lead_to_C`, and no ROLE_C draft in docs/loop/stages/drafts (role R has `ROLE_R_DRAFT_20261203.md`, role C has none). The task text exists: `docs/loop/stages/CAUSAL_PROBE_ROLE_C.md` | B1 steps P7 (line 40) and section 10; DECISIONS line 11251 ("role C folder and rules absent") | unpaid laptop (a helper drafts the rules, settings and start file; Opus check) |
| O5 | The R to C copy: the two B1 run folders' `light_run_summary.json`, `plan.json` and `results\`, plus STS-equivalent B1 staging files (six `b1\replay_prompts.json` and `staged_digests.json`), with `B1_REPLIES_DIGESTS.txt` and `CAUSAL_B1_RUNS_MANIFEST.json` (a7d6f1a6...), to `RR\_xfer\R_to_C\causal_b1_local\<m1|m2>\<run id>\`. Not done: `R_to_C\causal_b1_local` absent | B1 steps section 9 step 3; DECISIONS line 11251; D-1288 ("launches once its role C setup and R_to_C copy are done") | unpaid laptop, lead (file copy, no read) |
| O6 | Role C's digest check: role C recomputes the list with `causal_b1_replies_digest.py` 477e71db on its copy, writes `_handoff\CCAUSAL_B1_REPLIES.json`, and it equals the lead's list_sha256 afdb0420... and reply_records_list_sha256 a12049ab... Absent | addendum point 5 (lines 96 to 98); B1 steps section 9 step 4; prereg note B4/B5 | role C session, unpaid |
| O7 | The B4 precondition: the composition step's refusal of any B1 replies digest other than afdb0420 "is built and proved, with a fixture whose check is neutralised (a wrong digest passes) and then restored (the wrong digest is refused), and its file and SHA-256 recorded in DECISIONS before the Shimmer pass is launched". Not built: no rows adapter or digest gate under benchmark/baselines or external/s05/CAUSAL_B1, and no DECISIONS line | prereg lines 265 to 272; prereg section 10 item 3 | unpaid laptop, helper build (fixtures only) |
| O8 | Slot: 2 of the 4 machines. At 09:40 the guard reads 4 running (ContraDoc m1 and m2, dev36 d02 and d03). D-1288's wave plan gives the 12:10 and 12:11 slots (ContraDoc's end) to dev36 d04 and d05, and puts the causal pass "in a free slot". The causal pass at 12:10 needs a lead decision moving d04 and d05 to the next free slots (D-1255's order puts the causal arms first; dev36's R stays 18:06 and a later chunk is read on its own line, DECISIONS line 11298) | D-1232; D-1255 (1); D-1288 plan; guard reading below | lead decision, no spend |
| O9 | Launch records: `LS\passes_causal_shimmer.json` (hash equal to 20975088), the dry checks, the forecast line in DECISIONS, the start file `docs\loop\private\role_starts\start_causal_shimmer_launch.cmd` (CRLF, its SHA-256 in the forecast line) | prereg section 6 line 185; addendum point 7 | unpaid laptop, lead, after O3 |

Not prerequisites:

- The rows adapter for budgeted scoring (prereg section 5 line 167: "not a launch slot ... built ... before role C
  scores"). O7 can be built inside it, but only the refusal and its proof are needed before launch.
- Role R's cloud read (its set-up gaps R1 to R9 stay open). The cloud column is used if read by the Shimmer pass's
  read time (addendum section 3 table, line 58 row); it does not hold the launch.
- A further addendum for quote_read or causal_quote_gate (both unchanged, checked above).
- A new fields prompts build by role B (addendum point 3 last bullet): not needed, since causal_probe_prompt.json,
  causal_engine.py, the adapters and causal_probe.py are unchanged at 35ecbe91.

Contingency, recorded now: if the two passes' factor records later differ in resolved model, checkpoint, decoding,
allowance or machine type, B1 runs again inside a Shimmer pass (form both, 538 calls); that pass would not fit run 50
on 2 machines at item 15 with 3 parts and needs its own sizing (OPEN, only if it happens), under the 5.00 step cap or
a decision (addendum point 5).

## 3. Commands and requests for each open item, and what runs in parallel

Can start now, in parallel (three lanes; at most two role sessions at once, LOOP-IO-A):

- Lane 1 (lead, laptop): O1, O2, O5, then O8's decision.
- Lane 2 (role B session): O3.
- Lane 3 (helpers, laptop): O4 drafts and O7 build, each with an Opus check; then role C session O6 (role session
  2 of 2, after or beside lane 2).

### O1 and O2 (lead, unpaid)

```
git -C M tag causal-shimmer-35ecbe91 35ecbe911bae93f576e1f5553f4d3343c1e661e1
```
(tag name OPEN: the lead's own naming; a local tag only, pushed to backup-private by `tools/loop/backup_private.py`,
never to origin.) Re-hash proof for the note (LF-folded, at both commits; the lead re-runs it and pastes its counts):
```
cd /d M
py -3.12 -X utf8 -c "import subprocess,hashlib,re,sys; t=open('docs/loop/stages/CAUSAL_PROBE_PLAN.md',encoding='utf-8').read(); rows=re.findall(r'^\| `([^`]+)` \| `([0-9a-f]{64})` \|',t,re.M); print(len(rows),'rows'); [print(c, sum(hashlib.sha256(subprocess.run(['git','show',c+':'+f],capture_output=True).stdout.replace(b'\r\n',b'\n')).hexdigest()!=h for f,h in rows),'differ') for c in ('7eef5b61','35ecbe91')]"
```
Expected: `35 rows`, `7eef5b61 0 differ`, `35ecbe91 0 differ` (09:40 reading by the same method in a shell).
Then: the DECISIONS trigger line (own id) with (a), (b), (c), the tag, the 35-row result, the nine pins plus
shimmer_system.py and its config unchanged, light_run a7c40f85 equal to the B1 pass, pin and lock equal, "the fix
does not touch the causal path", no further addendum needed, version label "new Shimmer 35ecbe91"; a dated note under
the plan's section 9 (rows unchanged, commit, reason) and a dated note at the end of the prereg naming 35ecbe91 for the
Shimmer pass. Both notes are written before any causal reply or figure, as the addendum requires.

### O3 (role B, unpaid; mirror of D-1271's R2 route, which worked)

Request `REQUEST_ROLE_B_CAUSAL_SHIMMER_STAGE.md` built from `REQUEST_ROLE_B_CAUSAL_B1_STAGE.md` (and its R2 form) with
only these changes, step 4 run through a pinned runner made by the same make_runner route as `run_causal_b1_stage.py`
(D-1271: the permission layer refuses a command line naming the prompts files):

```
py -3.12 -I -X utf8 work\causal_shimmer_stage\causal_b1_stage.py --code RR\B\code_causal_shimmer --subset RR\_xfer\B_to_C\causal_cloud_b1_subset.json --subset-sha256 725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02 --full RR\_xfer\B_to_C\causal_probe_prompts_cladder.json --full-sha256 c70468d4390ce104dbef4b0c8a46e844d17e24a42171305edb0d2de0ab1c06f6 --full RR\_xfer\B_to_C\causal_probe_prompts_corr2cause.json --full-sha256 c232ada9b3899c62e3595b98659e18ac921f08cfc599673f2a3fc6a5b191507d --expect-count 269 --expect-sets cladder=144,corr2cause=125 --staged RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\staged --passes RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\passes_causal_shimmer.json --form fields --machines 2 --parts 3 --prefix cs1 --commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 --handback RR\_handoff\BCAUSAL_SHIMMER_STAGED.json --workload-tar <same w01.tar.gz copy as the B1 staging> --items-json <same items.json copy>
```

- Stager copy held to 449dca7c (unchanged since D-1269). `--commit` is now given: light_run a7c40f85 has the bound
  reader (stager lines 269 to 271), so the staged folder is read by 35ecbe91's own reader, as the run will.
- Code: a worktree `RR\B\code_causal_shimmer` at 35ecbe91 from the already-delivered `lead_31c856c3.bundle`
  (verified, holds 35ecbe91), or a fresh bundle of a ref at 35ecbe91 (`git -C M branch xfer/causal-shimmer-35ecbe91
  35ecbe91`, `git -C M bundle create ... refs/heads/xfer/causal-shimmer-35ecbe91`, `bundle verify`, `list-heads`).
  Which one: OPEN, lead's choice; the existing bundle saves a 60 MB copy.
- Prefix `cs1` (items cs1_m1a, cs1_m1b, cs1_m1c, cs1_m2a, cs1_m2b, cs1_m2c): a proposal; any prefix other than cb1.
- The B1 staging's workload-tar and items-json copies came from `_xfer\lead_to_B\causal_b1_stage\` (request line 66);
  the lead places the same files (held to 926060bb... and 783fd2f8..., stager lines 331 and 332) in the new request
  folder `_xfer\lead_to_B\causal_shimmer_stage\`.
- Start file `start_b_causal_shimmer_stage.cmd` (CRLF, allow-listed, `role_start_check` PASS), started through
  `tools/loop/role_starter.py`. Hand-back: counts and digests only. About 10 to 20 minutes (B1 staging R2 01:33 to
  about 01:38).

### O4 (helper drafts, then the lead places; unpaid)

A helper writes, from the role B, N and S patterns and `CAUSAL_PROBE_ROLE_C.md`, as role R's were written
(CAUSAL_ROLE_R_SETUP_GAPS section 1): `docs/loop/stages/drafts/ROLE_C_DRAFT_20261203.md`,
`role_settings_C_DRAFT_20261203.json` (read rules: R_to_C and lead_to_C only for this step, no key folder needed for
the digest check), `REQUEST_ROLE_C_CAUSAL_B1_REPLIES.md` (recompute the list with the delivered
`causal_b1_replies_digest.py` 477e71db on its own copy under `R_to_C\causal_b1_local`, write
`_handoff\CCAUSAL_B1_REPLIES.json` with list_sha256, reply_records_list_sha256, file counts 161 and 160, records 269,
time; counts and digests only; STOP), and `start_c_causal_b1_replies.cmd` (CRLF). One Opus check. Lead then:
```
mkdir RR\_xfer\lead_to_C\causal_b1_replies
copy M\external\s05\CAUSAL_B1\causal_b1_replies_digest.py RR\_xfer\lead_to_C\causal_b1_replies\
```
copies ROLE_C.md and role_settings_C.json into `RR\C\` (SHA-256 recorded in DECISIONS), adds the start file to
ALLOWED_STARTS.json, `role_start_check` PASS, and starts it with `role_starter.py` after O5.

### O5 (lead, unpaid; copy only, no file opened)

Which run folder is m1: `light-20261203T014002-7eef5b61` or `light-20261203T014032-7eef5b61` is OPEN here (the
manifest names m1 and m2 by the `--run m1=...` arguments the lead gave at 02:13; read the lead's own 02:13 command or
each folder's plan.json SHA-256 against the manifest's plan_sha256 m1 b67df6a5..., m2 d3eda9e7...). Then, per run:
```
robocopy OUTB\<run id>\results RR\_xfer\R_to_C\causal_b1_local\<m1|m2>\<run id>\results /E /COPY:DT /R:0 /W:0
copy OUTB\<run id>\light_run_summary.json RR\_xfer\R_to_C\causal_b1_local\<m1|m2>\<run id>\
copy OUTB\<run id>\plan.json RR\_xfer\R_to_C\causal_b1_local\<m1|m2>\<run id>\
```
and once: the six `RR\_xfer\B_to_lead_dev\CAUSAL_B1\staged\cb1_*\b1\replay_prompts.json` (keeping their item folder)
and `staged_digests.json` into `RR\_xfer\R_to_C\causal_b1_local\staged\`, plus `B1_REPLIES_DIGESTS.txt` and
`CAUSAL_B1_RUNS_MANIFEST.json` beside them. Self-check before role C: run the digest script on the copy, it must print
list_sha256 afdb0420...:
```
py -3.12 -I M\external\s05\CAUSAL_B1\causal_b1_replies_digest.py --run m1=RR\_xfer\R_to_C\causal_b1_local\m1\<run id> --run m2=RR\_xfer\R_to_C\causal_b1_local\m2\<run id> --out-list <scratch>\copy_list.txt --out-manifest <scratch>\copy_manifest.json
```
(Writing into `_xfer\R_to_C` is a role exchange folder write; the protected-read hook allows writes. The lead never
opens the copied files.)

### O6 (role C session, unpaid)

Starts after O4 and O5. Answer expected within about 15 minutes. The lead reads only `CCAUSAL_B1_REPLIES.json`
(two SHA-256 and counts) and records a Result line citing it. Unequal digests: STOP, no launch.

### O7 (helper build, unpaid)

A small refusal, e.g. `external/s05/CAUSAL_B1/causal_b1_digest_gate.py` (name OPEN): given a B1 replies tree it
recomputes the list with the pinned 477e71db logic and refuses unless list_sha256 equals afdb04201a97b349f7898f7806923ea10bec789b35ba94ba671e88c15b473526;
its test on invented fixtures: correct digest passes, wrong digest refused, the check neutralised (wrong digest passes),
restored (refused). The rows adapter (prereg 10.3) later calls it before `compose`. File and SHA-256 recorded in
DECISIONS before launch (prereg B4). One Opus check.

### O8 (lead decision, no spend)

A DECISIONS line: the causal Shimmer pass takes the first two slots that free (ContraDoc m1 and m2, deadlines 12:07
and 12:09), and dev36 d04 and d05 take the next two (d02 and d03 end, planned 12:35, 12:36); d06 to d09 move by the
same step; dev36's R stays 18:06 and any chunk launched after its planned time is read on its own line (DECISIONS line
11298). If the lead keeps D-1288's order instead, the causal pass waits for d02 and d03 to end (about 12:35).

## 4. Launch commands (paid, 2 A10, each in the background with its own log)

Dry checks first (unpaid, from M; same as the B1 steps section 5 with the commit, staging and component changed):
```
cd /d M
py -3.12 -X utf8 -c "import sys,json; sys.path[:0]=['tools/loop','tools','scripts']; import light_run as l; c=sys.argv[1]; f,t=l.code_package(c); p=json.load(open('external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json','rb')); need=['benchmark/baselines/causal_probe.py','benchmark/baselines/replay_prompts.py','benchmark/baselines/bare_model.py','benchmark/baselines/b1_prompt.json','scripts/causal_engine.py','benchmark/baselines/causal_probe_prompt.json']; print(len(f),'files; missing',[n for n in need if n not in f]); print('decoding',l.decoding_refusal(f,p)); print(l.system_decision('B1',c,None,sys.argv[2])); b=l.bound_declaration(f); dec=b.__enter__(); rows,payload=l.item_list(sys.argv[3],sys.argv[4].split(','),json.load(open(sys.argv[5])),['B1'],dec); b.__exit__(None,None,None); print([(r['id'], r['b1']['replay']['prompt_count']) for r in rows])" 35ecbe911bae93f576e1f5553f4d3343c1e661e1 "causal Shimmer arm E, new Shimmer 35ecbe91, D-1245" <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\staged cs1_m1a,cs1_m1b,cs1_m1c,cs1_m2a,cs1_m2b,cs1_m2c external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json
```
Must print `missing []`, `decoding None`, a component-mode decision, and six items summing to 269 equal to role B's
hand-back. (The `item_list` call signature with the bound declaration is the ContraDoc prereg's line 322 form; the
B1 steps' older form without it ran against fd87235d. If the call refuses, read `item_list`'s signature at a7c40f85
before changing anything.) Then:
```
mkdir M\external\s05\CAUSAL_SHIMMER_LIGHT
copy RR\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\passes_causal_shimmer.json M\external\s05\CAUSAL_SHIMMER_LIGHT\
certutil -hashfile M\external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json SHA256
```
(must be 20975088...; the B1 pass's value was the CRLF form, D-1271 line).

Guard reading right before each launch (read-only, the B1 steps section 6 command):
```
cd /d M\tools
py -3.12 -X utf8 -c "import sys,time; sys.path[:0]=['.','loop','../scripts']; import loop_budget_guard as g; s,r,c,rows=g.ledger_state(g.reaper_ledgers(), time.time()); L=g.read_spend_limits(); print('spend %.2f running %d caps %.2f ceiling %s max %s' % (s,len(r),c,L.get('remaining_ceiling_usd'),L.get('max_running_machines'))); print([x.get('instance_name') for x in r])"
```
m1 only while running loop machines are at most 2; m2 65 s after m1's `launch_intent` line.

The launches, in `start_causal_shimmer_launch.cmd` or PowerShell with the component string quoted whole:
```
cd /d M
if not exist output\light_runs\CAUSAL_SHIMMER_logs mkdir output\light_runs\CAUSAL_SHIMMER_logs
py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 --pin external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock external\s05\LIGHT_RUN\install.lock --staged <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\staged --items cs1_m1a,cs1_m1b,cs1_m1c --arms B1 --component "causal Shimmer arm E, new Shimmer 35ecbe91, D-1245" --b1-passes external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json --purpose causal-shimmer-m1 --types gpu_1x_a10 --hold-minutes 59 --run-minutes 50 --item-minutes 15 --out output\light_runs\CAUSAL_SHIMMER > output\light_runs\CAUSAL_SHIMMER_logs\m1.log 2>&1
py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 --pin external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock external\s05\LIGHT_RUN\install.lock --staged <USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CAUSAL_SHIMMER\staged --items cs1_m2a,cs1_m2b,cs1_m2c --arms B1 --component "causal Shimmer arm E, new Shimmer 35ecbe91, D-1245" --b1-passes external\s05\CAUSAL_SHIMMER_LIGHT\passes_causal_shimmer.json --purpose causal-shimmer-m2 --types gpu_1x_a10 --hold-minutes 59 --run-minutes 50 --item-minutes 15 --out output\light_runs\CAUSAL_SHIMMER > output\light_runs\CAUSAL_SHIMMER_logs\m2.log 2>&1
```

Values and their status:

| Value | Set to | Source or why OPEN |
|---|---|---|
| `--hold-minutes` | 59 | addendum point 7 "the same" as the B1 pass; cap 59 x 0.041925 = 2.474 a machine; 2 caps 4.95 under the 5.00 step cap. Hold 60 gives 2.516 a machine, 5.03 for two, over 5.00 |
| `--run-minutes` | 50 | B1 pass forecast line (DECISIONS line 11239); B1 real remote 1,427 and 1,256 s |
| `--item-minutes` | 15 | as the B1 pass. Reaper end about 1.95 x 59 - 10 = 105 min; light_run's longest follow 12 + 50 + (2 x 15 + 5) + 4 = 101 min, inside it. OPEN risk: fields replies are longer than B1 replies and no light-path measurement of the fields form exists. B1 items took 287 to 445 s for about 45 calls (6.4 to 9.9 s a call); 45 fields calls fit 15 minutes up to 20 s a call. Item 20 would need hold 62 or more (cap 5.20 for two, over 5.00), so the safer lever is `--parts 4` at staging (about 34 calls an item, fits up to 26 s a call), which costs one more model load per machine. Lead's choice before O3 is placed |
| `--types` | gpu_1x_a10 | addendum point 5: cross-machine-type pairs refused; never another type on a relaunch |
| `--component` | "causal Shimmer arm E, new Shimmer 35ecbe91, D-1245" | addendum point 7. The addendum's phrase "the same with" could also mean the B1 pass's full text with this replacement; the short form is the addendum's quoted text. Recorded word for word in the forecast line |
| Machines | 2, 65 s apart | addendum point 7 |
| `--staged`, items, passes path | as above | OPEN until O3's hand-back (prefix and count per item printed by the stager) |
| Relaunch | one, 60 s later, only for a machine that never started (rule 27) | B1 steps section 7 |
| Fetch fallback | at launch + 95 min if no summary: `py -3.12 -X utf8 M\tools\loop\light_run.py fetch --name <machine> --out <OUTS\light-...> --wait-minutes 15` | B1 steps section 7 |

## 5. Money and read time

- Cost line for the forecast: "causal Shimmer pass (E, fields form), 269 prompts at 35ecbe91, 2 A10, hold 59, run 50,
  item 15: guard forecast 2 x 1.649 = 3.30, caps 2 x 2.474 = 4.95 (step cap 5.00, the worst case 5.00 in the D-1276 /
  D-1280 table, NEG_DEV36_RESIZE_ADDENDUM 5cb6433b), expected 1.9 to 2.4 by the addendum; the B1 pass's real run
  (about 28 to 30 minutes a machine, DECISIONS line 11249) suggests about 0.6 to 0.7 a machine if the fields form is
  as fast; Lambda only, the 750 limit counts Lambda spend only (D-1288); under the 50 USD step pre-approval (D-1127)."
- Launch rule at each launch (the guard enforces it, D-1288 check E): spend + running caps + 4.95 + 0.1505 x
  (running machines + 2) within the guard limit (750, budget less 1 in `per_run_cap`, 749). Reading at 09:40:55: spend
  712.43, running 4, caps 15.68 (ContraDoc 2 x 3.7733, dev36 d02 and d03 2 x 4.064). Worst case at 12:10 if ContraDoc
  closes at its full caps: 712.43 + 7.55 + 8.13 (d02, d03) + 4.95 + 0.60 = 733.66, fits. The whole queue at full caps
  does not fit at once (D-1288 check E: 764.7); the guard admits each launch as ended machines close at their real
  spend. A launch the guard would cut below its cap does not go.
- Read time: T0 = m1's `launch_intent` time from the clock; read time T0 + 120 minutes, written in the forecast line
  before the launch and never moved (prereg line 181, addendum point 7). At the read time, or both exit lines if
  earlier: one snapshot of OUTS; items not finished are read on their own later line (rule 13). Result line: per
  machine remote_exit, items at exit 0 with integrity passed (of 3), billed minutes and USD, termination confirmed.
  No local causal figure (B1, E or QS) is computed or read by the lead; role C scores B1, E and QS once after this pass
  (addendum point 6), and the two passes' factor records are compared in Python before scoring (addendum point 5).
  If launched at 12:10: read time about 14:10, both machines likely done by about 12:45.

## 6. Timeline to a 12:10 launch (all unpaid until the launch)

| Time from now | Lane 1 (lead) | Lane 2 (role B) | Lane 3 (helpers, role C) |
|---|---|---|---|
| 0 to 30 min | O1 tag and trigger line, O2 notes, O5 copy and self-check | O3 request, runner, start; session runs | O4 drafts and O7 build start |
| 30 to 75 min | O2 Opus check; O8 decision line | O3 hand-back read (counts only) | O4 and O7 Opus checks; O7 DECISIONS line |
| 75 to 120 min | O9 passes copy, dry checks, start file | | O6 role C session (2 of 2 role sessions) |
| by 12:05 | guard reading, forecast line with T0 rule | | CCAUSAL_B1_REPLIES.json equal, Result line |

The critical path is O4 then O6 (role C has never been set up for this probe).
