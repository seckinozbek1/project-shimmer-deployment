# Negotiation attempt 4: lead launch steps (draft, 2 December 2026 17:10 +0300; revised 17:20 +0300 under D-1207)

For the lead. Nothing here is launched, requested, sealed or started; these are the ordered steps the lead runs.
Source of every rule: docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md, back to DRAFT under D-1207 at commit 5600d885
(file SHA-256 f944e2516851de0108bbf2b0bfb2c3a398da363ff7654c1ac5fb458a89d54b5d; the FINAL mark of e5ce2afa, a48d2abb...,
is withdrawn). Prereg references below are by section (B9, B10, ...), since line numbers moved. Tool facts are from
the bound commit 87541262 (worktree .claude/worktrees/negatt4-form, clean, HEAD 87541262), the lead tip 4a59437f for
light_run.py and light_remote.py (D-1207), and the launch folder external/s05/NEG_ATT4_LIGHT (every nat4_* SHA-256
checked equal to the B12 pins on 2 Dec 17:05). Attempt 3's run folders under output/light_runs (plan.json,
light_run_summary.json, launch_state.json, results/run_results.json exit and seconds, results/status.json stage
seconds; no reply opened) give the measured times used below. No item, prompt, reply, key or label was opened.

## 0. Blockers and their state under D-1207 (read first)

D-1207 (17:09) decided all three blockers below and returned the prereg to DRAFT; Blockers 2 and 3 are written into
the prereg (5600d885). Blocker 1: D-1207's own rule did not fit under 750 (section 4); D-1210 (17:21) chose option 1
(item limit 56, run window 78, hold 114), written into the prereg at ac916c52. All three are closed. The prereg stays
DRAFT until P3 to P7, P13 and P14 exist (D-1210); its SHA-256 is recorded only then (P1). New blocker found while
writing P13: the cloud runner has no route that both accepts the rule-4 approval line and writes stop_reasons.json
(P13, NAT4_CLOUD_RUNNER.md section 3).

Original text of the three blockers (17:10), kept for the record; their state follows each.

- BLOCKER 1, the item timeout (B9 lines 462 to 469). light_run's `--item-minutes` is not a per-negotiation-item limit:
  light_remote.py (749f25de, `stage_run`, lines 338 to 357) runs each staged light-path item and arm as one `exec`
  subprocess with `timeout=plan['item_timeout_seconds']`, and nat4_stage.py stages one light-path item per chunk and
  arm (`h01_qs` holds the 4 items' b1 and system_advice prompts, 8 prompts plus the derived audit; `h01_qsr` the 4
  system_advice prompts plus audit). `--item-minutes 7` therefore gives the whole 4-item QS run 420 s. Attempt 3's
  measured run of the same shape took longer at smaller allowances: smoke, 4 items, one light item, 803.4 s
  (light-20261201T231932-02269d72, item timeout 2,400 s); chunks of 5 and 6 items 1,042 to 2,096 s (timeouts 3,600 and
  4,200 s). At 6,144 tokens a reply every QS and probably every QSR light item would end at exit 124 (timeout) with
  nothing returned. The rule run + 2N + 5 <= hold (line 466) cannot hold with an N that fits (for N 25: 40 + 50 + 5 =
  95 > 60). Needs a lead decision and a prereg change before the SHA-256 is recorded (hold, run and item minutes, and
  the B10 caps that follow from the hold), or a re-staging of one light item per negotiation item (a nat4_stage.py
  change, re-pinned in B12).
  State (D-1207, 17:20): recomputed in prereg B9 from attempt 3's measured staged items (slowest 349.4 s an item,
  c5; scaled to 6,144 by allowance ratio: QS 698.7 s, QSR 384.3 s an item); N 56, run 78, hold 195 under run + 2N
  + 5 <= hold. Worst case at caps 94.96 USD against 66.02 USD left: does not fit. Closed by D-1210 (option 1, hold 114,
  run 78, item 56), written into prereg B9 and B10 at ac916c52. Re-staging is not supported by the stager as built
  (nat4_stage.py CHUNK_ITEMS 4, one prompts file per chunk and arm from nat4_build.py), so it needs a builder and
  stager change; it is sized in section 4, option 2.
- BLOCKER 2, the guard's limit in the bound tree. light_run.py is run from the 87541262 tree (B9 line 470 to 474 pins
  its bytes, dabe3d1d; the lead tip's copy is fd87235d, so the lead tip cannot be used). That tree's
  tools/loop_budget_guard.py reads `ROOT/config/loop_spend_limits.json` (guard line 150), and at 87541262 that file is
  the D-1127 one: remaining 503 over the 197 baseline, a 700 USD hard limit, not the 750 of B10 (D-1164). With about
  683 USD committed (D-1206, 17:04) there is room for about 6 machines at a 2.516 cap, not 11. This is the same fault
  D-1205 and D-1206 met on e9cccd28's tree. Needs a lead decision of the D-1206 kind (for example: a separate clean
  worktree at 87541262 whose config/loop_spend_limits.json alone is the lead tip's D-1164 file, light_run.py and
  light_remote.py bytes still dabe3d1d and 749f25de, recorded with both blob hashes before the first launch; light_run
  ships the commit's blobs (`code_package(commit)`), so the shipped code is unchanged). Not decided here.
  State (D-1207): closed in the prereg (B9 run path). light_run.py and light_remote.py run from the main checkout at
  the lead tip, pinned to their blobs at 4a59437f: light_run.py fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde,
  light_remote.py 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 (the same blob as at 87541262); the
  guard tools/loop_budget_guard.py 4d458522... reads config/loop_spend_limits.json 1158d490... (D-1164, ceiling 750).
  Items and shipped code still from 87541262 (`--commit 87541262...`). Checked at the lead tip, no launch: the commit
  resolves, 027ec081 is an ancestor, light_run.py differs from dabe3d1d only by the sealed-set variant code (8ca8e6dc,
  4e444905). The pins dabe3d1d and the worktree launch are void.
- BLOCKER 3, `--component`. At 87541262 the declared system is quote_checked (config/shimmer_system.json), and
  light_run's `system_decision` (lines 709 to 736) refuses a one-arm run without `--component REASON`. The negotiation
  form rides the B1 slot only (`--arms B1`, replay pass; NEG_ATT2_LIGHT_PATH_NOTE.md line 24; attempt 3 plan.json arms
  ["B1"]), so every attempt 4 launch needs `--arms B1 --component "<reason>"`. The prereg names no reason text. The
  lead writes one fixed text in DECISIONS.md before the smoke; suggested, not pre-registered: "negotiation attempt 4,
  groups b1 and system_advice in the replay pass; QS and QSR composed after the run by neg_quote_compose (B5)".
  State (D-1207): closed in the prereg (B9). The lead-tip light_run still needs `--component` (checked: a B1 run
  without it is refused; with it, mode component). The text is "attempt 4 B1 arm, bare model (D-1196)", the same on
  every launch.

## 1. Preconditions (OPEN = not confirmed on 2 Dec 17:50; line numbers in the Source column are of the 17:10 file a48d2abb)

| # | Precondition | Source | State |
|---|---|---|---|
| P1 | Prereg FINAL, its SHA-256 recorded in DECISIONS.md under a decision id, before the unpaid fixture run and any launch | lines 19 to 21 | OPEN: DRAFT with no TO_FILL left (ac916c52, D-1210 timing written, file a23ad334); FINAL waits for P3 to P7, P13 and P14 (D-1210) |
| P2 | AL1 closed: no AL1 machine up | line 451, D-1193 | Confirmed: DECISIONS Result 16:09, all six AL1 machines ended exit 0 |
| P3 | Role S build at the bound commit (nat4_build.py d23ae1ea): config_sha256 differs from 3a0bef3b and equals the builder's, per arm and chunk item digests, token sum and maximum per arm under 24,000, empty-record count, provenance strings, recorded in DECISIONS.md at the hand-back | B3 item 5 (lines 187 to 200), B4 (lines 260 to 267) | OPEN, request ready: REQUEST_ROLE_S_NEGATT4_BUILD.md filled (ee5db89c, file d8ebda58), no TO_FILL; bundle made and verified (external/s05/NEG_ATT4_LIGHT/deliver/negatt4_build.bundle, 8d327f39, 4,024,544 bytes). Waits on the lead: role_start_check on start_s_negatt4_build.cmd (the fetch line changed form), written and answer_by stamped, placing into lead_to_S, the start through role_starter, then role S's hand-back |
| P4 | Panel overlap 0 (headline items in ESCALATION_ANSWERS.md); other than 0 refuses the launch | B3 item 4 (lines 183 to 186) | OPEN: the build hand-back's `panel_overlap` (nat4_build.py line 197) |
| P5 | Base model context holds largest prompt plus 6,144 | B3 item 6 | OPEN. Waits only on P3's hand-back: its `tokens.per_arm` maxima (b1, qs, qsr), each at most 24,000 (the build refuses over it), so at most 30,144 of the producer's 32,768 positions; the lead reads the three maxima from NAT4_HANDBACK.json and writes them in DECISIONS.md. Nothing else to build |
| P6 | Staged folder: nat4_stage.py (cbc0d2c9) on the build hand-back, 22 light items, light_run's own reading equal | B12 item 10, B9 role S steps (lines 477 to 482) | OPEN. Waits only on P3's NAT4_HANDBACK.json and NAT4_DONE.json in S_to_lead\NEGATT4; then the lead runs step 3.2 (`nat4_stage.py --expect-ids-sha256 7a78c82d...`, unpaid, laptop) and records the staged_digests and passes digests. The stager imports the lead tip's light_run (fd87235d), whose item_list is unchanged since 87541262 |
| P7 | The stager's unpaid fixture run at the new commit passes; the negotiation fixture checks green | B12 (lines 613 to 616) | Fixture part confirmed 2 Dec 17:48: test_nat4_stage.py (d4fd93a5) RESULT PASS and test_nat4_build_kept.py (cb3f3d46) RESULT PASS at the lead tip; in the bound worktree (87541262, clean before and after) tools/neg_advisor_d711_checks.py, tools/neg_structure_checks.py and tools/negatt4_form_checks.py (58 checks, 6 neutralisations) exit 0, no FAIL. OPEN part: the stager run on the real hand-back, which is P6 |
| P8 | Bound commit 87541262 as it is; config/neg_advisor_counterfactual.json absent and config/neg_counterfactual.json `enabled: false` at the launch commit | B12 (lines 549 to 553) | Confirmed for the worktree's HEAD 87541262 (clean); recheck in step 2 |
| P9 | light_run.py and light_remote.py at their D-1207 pins at the launch: fd87235d... and 749f25de... (lead-tip blobs at 4a59437f), run from the main checkout M | prereg B9 run path (D-1207) | Confirmed at 4a59437f (17:15); recheck in step 2, since other helpers commit on the lead branch (a changed light_run.py blob refuses) |
| P10 | Pin and install.lock as attempt 3 A1: pin_bcv_e9cccd28.json 56eedc87..., install.lock 2e585327... | line 475 to 476; attempt 3 prereg A1 and Annex A section 6 | Confirmed: external/s05/LIGHT_RUN, both hashes equal |
| P11 | The 750 rule at each launch: committed figure plus this cap at or under 750; each step under 50; the worst case at caps of every attempt 4 machine under 750 before the first launch | B10 | Worst case met on paper (D-1210): 11 machines at hold 114, cap 4.780 each, 52.57 USD; 13.45 left at the 17:12 reading (683.98 spent). OPEN at each launch: the guard read again before the smoke and before each wave |
| P12 | Claude API under 160 (warning 150), checked from the spend store before the cloud smoke and before the headline cloud run, cloud cap 3.5 | B10 (lines 521 to 524), D-1130 | OPEN: read at each cloud step. Read-only at 17:13: spent 88.44, open intents' caps 36.86 (15 GEN runs with no close line), so 125.30 plus 3.5 is 128.80, under 150 and 160 |
| P13 | Cloud runner for attempt 4: B1's texts byte for byte (NAT4_cloud_smoke_prompts.json, NAT4_cloud_prompts.json), 6,144 max tokens, max_retries 0, live model id recorded, through a role C intent | B9 lines 458 to 461 and 491 to 492; B12 (cloud_reference_b1 stop_reasons) | OPEN, BLOCKED on a route: runner written (external/s05/NEG_ATT4_CLOUD/nat4_cloud_run.py 82134a26; proof 14 of 14 PASS; note NAT4_CLOUD_RUNNER.md, a55fd814) with the FOR_SECKIN heading texts. The bound tree's check_approval refuses the rule-4 line and the lead tip's runner writes no stop_reasons.json: the lead decides the route (smallest: bring the stop-reasons change onto the lead branch and add a `lead` route) |
| P14 | Smoke go: nat4_smoke_go.py d49d6bad with its spec (prompts, answers and replay_measurement per arm, the provenance strings, the bound checkout), run in role S's laptop folders (D-1210) | B6 item 1, B9 | Spec written: NAT4_SMOKE_GO_SPEC_TEMPLATE.json (1ba2e250) and NAT4_SMOKE_GO_SPEC.md (81e3a978); proof test_nat4_smoke_go_spec.py (0239ce94) 7 of 7 PASS. OPEN: role S fills the smoke ids and per-arm files after the smoke runs; its smoke go request is written then |
| P15 | Where role S builds and scores | B9, B10 | Decided (D-1210) and checked by code read at 87541262: the build and the scoring load the B1 tokenizer and Python only, no model, files under 100 KB a machine, so role S's laptop folders; no role S machine rented (prereg ac916c52 B9, B10) |
| P16 | Seed 20261202 written before launch | B7 item 1 (line 326) | In the FINAL file; repeat it in the launch decision line |
| P17 | Escalation count 0 at launch: no attempt 4 headline item in ESCALATION_ANSWERS.md | B3 item 4 | Same as P4 |
| P18 | The gate line stands ("(gate failed)", 11 reds plus 292, 339, 395, 530), no wait | B12 (lines 626 to 634) | Confirmed: DECISIONS Result 16:45 |

## 2. Ordered steps

Paths: W = <USER_HOME>\local\shimmer-deployment\.claude\worktrees\negatt4-form (the bound tree, rechecked only;
light_run no longer runs from here, D-1207), M = <USER_HOME>\local\shimmer-deployment (light_run runs from here, the
lead tip), L = M\external\s05\NEG_ATT4_LIGHT, OUT =
M\output\light_runs\NEGATT4 (results land in the main checkout, never inside the worktree). Every time below comes
from Get-Date in the same command (memory: times from the clock). Each light_run call is a foreground process that
follows its machine to the end; start each in the background with its own log (`> log 2>&1`), never `start /b` from one
console without stdin closed (issue #348, light_run.py lines 524 to 527 now close it).

### Step 1. Record FINAL (unpaid)

First P3 to P7, P13 and P14 closed (the timing of Blocker 1 is written, D-1210, ac916c52; P15 decided), and the
prereg marked FINAL in a new commit. Then the DECISIONS.md line: decision id, that prereg commit and its file SHA-256,
seed 20261202, the `--component` text "attempt 4 B1 arm, bare model (D-1196)", the light_run pins fd87235d and
749f25de with the lead commit they were read at. Nothing launches before this line.

### Step 2. Recheck the bound commit and the run path (unpaid, about 1 minute)

```
git -C W rev-parse HEAD                      -> 87541262f11a53cb367f3015f8b208c9a64a3968
git -C W status --porcelain                  -> nothing
certutil -hashfile "M\tools\loop\light_run.py" SHA256     -> fd87235d...20bde  (D-1207 pin; the bound copy dabe3d1d is not used)
certutil -hashfile "M\tools\loop\light_remote.py" SHA256  -> 749f25de...a3bda55
git -C M diff --quiet HEAD -- tools/loop/light_run.py tools/loop/light_remote.py   -> exit 0 (no local change)
certutil -hashfile "M\config\loop_spend_limits.json" SHA256 -> 1158d490...0f55 (D-1164, ceiling 750)
git -C W cat-file -e 87541262:config/neg_advisor_counterfactual.json   -> fails (absent)
git -C W show 87541262:config/neg_counterfactual.json                  -> "enabled": false
certutil -hashfile "M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json" SHA256  -> 56eedc87...
certutil -hashfile "M\external\s05\LIGHT_RUN\install.lock" SHA256           -> 2e585327...
```
Any other output stops attempt 4 before any spend (B12 line 616 to 617).

### Step 3. Role S build and the lead's staging (unpaid)

1. Fill and place REQUEST_ROLE_S_NEGATT4_BUILD (BOUND_COMMIT 87541262f11a53cb367f3015f8b208c9a64a3968, the bundle, the
   times), start it through role_starter. Its hand-back prints `NAT4 built: 40 items (<digest>), smoke 4, chunks 10,
   tokens ..., empty-record items ..., panel overlap <n>, handback <sha>` (nat4_build.py line 299). Required: the 40-item
   digest 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c (the same sorted one-per-line form, ids_sha
   line 63; B8), panel overlap 0, every per-arm maximum at or under 24,000, config_sha256 not 3a0bef3b.... Record in
   DECISIONS.md: the build values of B3 item 5 and B4 (counts and digests only).
2. Stage (lead, no launch):
   ```
   py -3.12 -X utf8 L\nat4_stage.py --expect-ids-sha256 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c
   ```
   Must print `staged ...\staged: 22 items (h01_qs 8 h01_qsr 4 ... smoke_qs 8 smoke_qsr 4); 40-item digest 7a78c82d...;
   passes <12 hex>; staged_digests <sha>` and exit 0 (nat4_stage.py lines 150 to 153; counts QS items x 2, QSR items x 1).
   Exit 2 prints `refused: <reason>`. Record the staged_digests SHA-256 and the passes digest in DECISIONS.md.
3. The unpaid fixture run of B12 (lines 613 to 616) and P7 at the bound commit; a refusal stops attempt 4.

### Step 4. The smoke, T0 (paid; one gpu_1x_a10; with the 4-call cloud smoke)

Before: P11 and P12 checks written in DECISIONS.md with the time. Then, from M (D-1207):

```
cd /d M
py -3.12 -X utf8 -u tools\loop\light_run.py run --commit 87541262f11a53cb367f3015f8b208c9a64a3968 ^
  --pin M\external\s05\LIGHT_RUN\pin_bcv_e9cccd28.json --install-lock M\external\s05\LIGHT_RUN\install.lock ^
  --staged L\staged --items smoke_qs,smoke_qsr --arms B1 --component "attempt 4 B1 arm, bare model (D-1196)" ^
  --b1-passes L\passes_nval40.json --purpose negatt4-smoke --types gpu_1x_a10 ^
  --hold-minutes 114 --run-minutes 78 --item-minutes 56 --out OUT > M\output\light_runs\NEGATT4_logs\smoke.log 2>&1
```
(Prereg B9's values under D-1210. `--types gpu_1x_a10` only, no A100 (B9); `--purpose` is an id of the lead's
choosing, attempt 3 used `negatt3-smoke`.)

What it prints: `stage <name> at <n> s` lines while it follows (light_run.py line 840), then one JSON summary with
`remote_exit` 0, `machine.instance_type` gpu_1x_a10 and `timing`; exit 0 (line 898). A refusal before launch is one
line (`LightRefusal`); a guard refusal names the figure. The machine is ended at the run's end (no `--keep-warm`).

Record in DECISIONS.md at launch (header lines 21 to 23, B10 lines 523 to 524): T0 (clock time), the machine name and
the forecast and cap from `%LOCALAPPDATA%\shimmer_light\<name>\state.json` (`forecast_usd`, `cap_usd`, `deadline_epoch`,
and the guard's `decision` figures), the spend at launch, the run folder (OUT\light-<time>-87541262), the API total.

Cloud smoke at the same time: 4 calls on NAT4_cloud_smoke_prompts.json through the role C intent, 6,144 max tokens,
max_retries 0 (B9 lines 458 to 461, 491 to 492), after P12: `nat4_cloud_run.py --part precheck-smoke`, then `--part smoke`
(NAT4_CLOUD_RUNNER.md section 6). OPEN until P13's route is decided (the runner exists).

Fetch fallback: at T0 plus 5 + RUN + (2N + 5) + 1 minutes, if the summary has not come back (prereg B9 run path;
D-1132; 201 minutes at RUN 78 and N 56, 135 at RUN 90 and N 17):
```
py -3.12 -X utf8 tools\loop\light_run.py fetch --name <machine name> --out <OUT\light-...> --wait-minutes 15
```
It brings results.tar.gz back into the run's own folder, checks the hash and writes light_run_summary.json marked
fetched (light_run.py lines 945 to 948).

### Step 5. Smoke go (unpaid; Python in role S's laptop folders, D-1210, P15; spec NAT4_SMOKE_GO_SPEC.md)

Role S: `neg_advisor.py answers` on the smoke results and the cloud smoke texts, then
`py -3.12 -X utf8 nat4_smoke_go.py --spec <smoke_go_spec.json> --out <smoke_go.json>`. Exit 0 every arm go, 2 an arm
no-go, 4 a malformed spec (nat4_smoke_go.py lines 16 to 20). Checks (a) to (e) of B6 item 1. Record in DECISIONS.md,
before any chunk reply exists: per arm go or no-go with reasons, coverage per arm (printed, never a gate), the go
file's SHA-256 (it goes to nat4_rows.py `--expect-smoke-go-sha256`), the time. A no-go of any arm: no chunk and no
headline cloud run; the smoke's replies are still scored (B6 items 2 and 4, rule 20).

In the same DECISIONS.md line, before the first chunk launch (B9 lines 483 to 490): the planned chunk launch C and the
read time R as clock times (section 3).

### Step 6. The chunks, in waves (paid; 10 gpu_1x_a10; only after the go line)

Order fixed: h01 to h10 (B3 item 3, B9 line 456 to 458). Waves of 3, 60 s between waves (rule 27; B9 lines 455 to 457):
wave 1 h01, h02, h03 at C; wave 2 h04, h05, h06 at C + 60 s; wave 3 h07, h08, h09 at C + 120 s; wave 4 h10 at C + 180 s.
Inside a wave the three calls start a few seconds apart; the guard's ledger lock admits one decision at a time and each
waits its turn (light_run.py `guard_decision`, up to 40 tries 6 s apart). One line per chunk, from M, the smoke line with:

```
--items hNN_qs,hNN_qsr --purpose negatt4-hNN ... > M\output\light_runs\NEGATT4_logs\hNN.log 2>&1
```
Each prints as the smoke. Before each launch: the 750 check (P11); if the guard would refuse, cloud items are cut
first, never B1, QS or QSR (B10 lines 515 to 519), and a cut is recorded as `--cloud-cut cut` for scoring. A refused
A10 start: one retry after 60 s, then in the next wave, in its fixed place; never another type (B9 lines 452 to 455).
If the last chunk will launch later than C + 180 s, a new read time (its actual launch plus 75 minutes) is written
before that launch, never after any chunk reply is seen (B9 lines 486 to 488).

Record in DECISIONS.md at each launch: chunk, machine name, launch clock time, forecast and cap from state.json, the
guard's committed figure and the spend at launch, the run folder. While waiting: machine state and finished-item counts
only, no coverage, reason or token count (attempt 3 A4 (iii), carried by line 43 to 44).

Headline cloud run: after the go line, with wave 1: 40 calls on NAT4_cloud_prompts.json, after the P12 check (B6
item 4, B9 line 491): `nat4_cloud_run.py --part precheck-headline`, then `--part headline`. OPEN until P13's route is
decided.

Fetch fallback: for each chunk at its own launch plus F = 5 + RUN + (2N + 5) + 1 minutes (C + F to C + F + 3), the
fetch line of step 4 with that chunk's machine and run folder.

### Step 7. Read time (unpaid; Python and the tokenizer in role S's laptop folders, D-1210)

At R: one fetch snapshot is begun; nothing is added to it after (B7 item 1, lines 336 to 343). Record its manifest
SHA-256 and the fetch time in DECISIONS.md before scoring. Then place the scoring request for role S (no count of any
attempt 4 reply is opened before R): `nat4_rows.py score` with `--expect-manifest-sha256 <snapshot>`,
`--health` (HEALTH_VAL40.json) `--expect-health-sha256 a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677`,
`--expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a`, `--smoke-go`
`--expect-smoke-go-sha256 <step 5>`, `--expect-ids-sha256 7a78c82d...`, `--cloud-cut none|cut`, `--line read-time`;
then nat4_budgeted_rows.py (seed 20261202, `cap-batch` at most 30 per arm) and the escalation batch to
docs/loop/private/ESCALATION_QUEUE.md for Seckin (B7 item 5). Items after the snapshot go on `--line late` (rule 13).

## 3. Read-time arithmetic (B9 lines 483 to 490, with the launch rules above)

- T0 = the smoke's launch (clock time from Get-Date).
- C = the planned launch of wave 1, set after the go line. Last chunk planned launch L = C + 3 min (4 waves, 60 s
  apart).
- Read time R = L + (5 + RUN + (2N + 5) + 10 + 1) min (prereg B9, D-1207): boot and upload, the run window, the items
  in hand, fetch composition and scoring, margin. Option 1 (RUN 78, N 56): L + 211 = C + 214. Option 2 (RUN 90, N 17):
  L + 145 = C + 148. D-1196's 75 is void.
- Fetch fallback per machine = its launch + (5 + RUN + (2N + 5) + 1) min: option 1 201, option 2 135; smoke T0 + F;
  h01 to h03 C + F, h04 to h06 C + F + 1, h07 to h09 C + F + 2, h10 C + F + 3.
- Machine stop by the reaper: launch + cap / 1.29 h less 10 min, about 1.95 x hold less 10 min: option 1 212 min,
  option 2 241 min (B10).
- Example (not a plan, option 1): go written 18:30, C 18:32, L 18:35, R 22:06; fetch fallbacks 21:53 to 21:56.
- Expected, not a bound: at the scaled forecast a machine is done about 6.5 + 77.7 + 4.5 = 89 minutes after launch
  (about 1.9 USD), so most results come back long before R; R stays the pre-registered time.

## 4. Money (B10) and the open choice for Blocker 1

Guard reading, read-only, 2 Dec 17:12 +0300 (`loop_budget_guard.ledger_state(reaper_ledgers())`,
`read_spend_limits()`, the lead tip): spend 683.98 USD, 0 loop machines running, running caps 0, ceiling 750 (D-1164);
left 66.02. Overrun reserve 0.1505 per running machine plus one. The gate machine already ran (1.462, in the spend).
Cloud (API, own ceiling, not counted toward 750): 125.30 committed plus 3.5 is 128.80 of 160 (P12).

Measured basis (prereg B9): attempt 3's staged items, slowest 349.4 s a negotiation item (c5, 6 items in 2,096.2 s;
the others 200.8, 208.4, 271.8, 286.7 s); split B1 116.5 s, Shimmer and audit 232.9 s (attempt 3's 82 to 164 estimate);
scaled by allowance ratio to 6,144 (B1 x 3, Shimmer x 1.5, QSR x 1.1 more): QS 698.7 s and QSR 384.3 s an item; set-up
5.5 minutes. Per machine (4 items): QS staged item 46.6 min, QSR 25.6 min.

| Sizing | N | RUN | Hold | Forecast | Cap | 11 light at caps | plus role S (2 x 2.516) | Left under 750 | Reaper stop | Change needed |
|---|---|---|---|---|---|---|---|---|---|---|
| D-1207 as decided: run + 2N + 5 <= hold | 56 | 78 | 195 | 5.450 | 8.175 | 89.93 | 94.96 | -28.94 (does not fit) | 370 min | none; not launchable |
| Option 1: the same N and RUN, hold sized so the guard deadline covers the controller bound 12 + RUN + (2N + 5) + 4 = 211 min (PLAN_750 section 1), i.e. 1.95 H - 10 >= 211 | 56 | 78 | 114 | 3.186 | 4.780 | 52.57 | 57.61 | 8.41 (13.45 with role S on the laptop) | 212 min | a rule change only (no code, no re-pin): replaces run + 2N + 5 <= hold in prereg B9 |
| Option 2: restage one negotiation item per staged item (8 staged items a machine), D-1207's rule kept; 2 min assumed per extra model load (6 extra a machine, not measured) | 17 | 90 | 129 | 3.606 | 5.408 | 59.49 | 64.52 | 1.50 (6.53 with role S on the laptop) | 241 min | nat4_build.py and nat4_stage.py change (CHUNK_ITEMS, one prompts file per item and arm), new fixture proofs, B12 re-pins, nat4_rows.py manifest check, before role S's build |

Decided: option 1 (D-1210, 17:21), written into prereg B9 and B10 at ac916c52, with role S on the laptop (P15), so the
worst case is 52.57 USD and 13.45 is left under 750 at the 17:12 reading. The text below is the recommendation as it
stood before D-1210.

Recommendation: option 1, the smallest change. It keeps the staged form, the tools and
every pin; the hold is the guard's forecast basis, and the cap (1.5 x forecast) already covers the controller's full
late window, which is what the cap is for. Under PLAN_750's rule (c) (room for attempt 4 = 750 - 683.98 - R 6.59 - M
1.5 = 57.93) option 1 fits with the role S machines rented (57.61, 0.32 to spare before overrun) and with 5.36 to spare
if role S builds and scores on the laptop (P15). Option 2 fits under 750 only by 1.50 with rented role S machines and
fails PLAN_750's rule (c). Every later loop launch (ContraDoc, PLAN_750 L1 and L2) waits for attempt 4's machines to
end under either option. The lead writes the choice as a dated decision; then prereg B9 and B10 get the values.
