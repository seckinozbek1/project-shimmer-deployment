# Attempt 4 confirmation on 20 items: launch steps (3 Dec 2026; D-1334, D-1335; pass line NEGATT4_CONFIRM20_PASS_LINE_20261203.md; rule 32; rule 20)

Status: prepared while the dev36 C2 run is still going. Nothing here runs before C2 passes
docs/loop/stages/ND36_C2_PASS_LINE_20261203.md (with amendment A1). Nothing in this folder launches, starts a role or
touches the network by itself. Every command below is run by the lead, one per call, from anywhere (all paths absolute
and in double quotes). No em dashes.

Tooling folder (after the merge into the lead): `"<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20"`,
written `T` below. Main checkout `M` = `"<USER_HOME>\local\shimmer-deployment"`. Light folder
`L2` = `"<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20"` (PLAN.json, staged, specs, launches,
passes_nval40.json). Results land in `"<USER_HOME>\local\shimmer-deployment\output\light_runs\NAT4C20"`.

## Settled questions (role S's open points in CONFIRM20_PACKAGE_PLAN.md)

1. The arm is QS (D-1150): system_advice built with C2's config, composed with attempt 4's stored B1 answers on the
   same 20 items. QSR is not run. Its stored attempt 4 answers fill the QSR slot so that nat4_rows runs on its usual
   four arms, and it is reported as "QSR attempt 4 (stored, not run)".
2. B1, cloud and QSR are reused from storage: attempt 4's score_r3 manifest (50204faf..., D-1278), with the 20 items
   filtered out of it by c20_compose.py. No B1 pass runs on a machine. The light run's `--arms B1` is the light path's
   name for its one arm, and its replay pass `nval40` (attempt 4's passes file, 72e7077a) carries the system_advice
   prompts and their position audit.
3. The staging tool is `T\c20_stage.py`, not nat4_stage.py. nat4_stage.py staged attempt 4's two-group prompts files
   (b1 plus system_advice) and its own chunk names; this run stages system_advice only, from the C20 hand-back, in light
   items of at most 3 prompts (role S's draft said chunks of 4; 3 keeps each light item under its 38-minute item limit
   at the ceiling time of 728 s a prompt).
4. Role S builds with `T\c20_build.py` at C2 (ce57a0e1) from its own val40 set and CONFIRM20_IDS.txt (e751d768...);
   the lead never opens the ids, items, prompts or replies.

## For the lead's decision before any C2 result is read: the stand-in scoring route

The attempt 4 scorer (nat4_rows.py 11a716b2 with nat2_score.py 7a72817d, its 13 code pins at 87541262) cannot read a
prompts file built at C2: the bound tree's `neg_advisor.check_config` refuses it ("the advice template fills
{retrieved} once"), proven on a fixture build (C2 tree build, 87541262 `read_file`: refused). Of the pinned files, all
but score_neg_advisor.py, neg_reading_check.py, reread_replies.py and answer_form.py differ at C2, so the scorer cannot
be pointed at the C2 tree either without changing it.

The route built here keeps the scorer unchanged: each C2 reply is composed under attempt 4's own QS prompts file of the
same item (a stand-in header naming that file's digest; the answer rows are C2's, unchanged). It holds because the
quote gate reads only item-derived slots ({mandate}, {positions}, {articles}, {retrieved}, the last empty with
retrieval off), and the item a C2 prompt embeds is JSON-equal to the one attempt 4 embedded (proven on fixtures).
c20_compose.py checks that equality for every one of the 20 and refuses otherwise ("the stand-in does not hold"); a
child on the bound tree reads every stand-in prompts file with `na.read_file` and refuses retrieval on. The C2 replies
are read again at the C2 tree (reread_replies, unchanged there) and cut at the allowance by the pinned
`nat4_rows.at_allowance`.

This needs a decision line (D_SCORE) and an Opus check of c20_compose.py before any C2 result exists, as the pass line
asks of every scoring choice. If it is refused, the alternative is a re-pinned scorer at C2, which needs its own bar
and decision.

## Parameters

| Name | Value |
|---|---|
| C2 | ce57a0e1d8b229113a25f340c08db8f779a8d90a (fix/nd36-coherent2) |
| VARIANT | benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json |
| CFG_FILE_SHA | 9802a7ef731707172b41e4d43fb708c9787f67913f444f8e1b924d8047db8b9b |
| CFG_SHA | 7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980 (allowance 6144, reason_first, strategy_line on) |
| IDS_FILE_SHA | e751d7684a42a050ffdebac71fa8f4c3b663ebe202a69448f3c0900e71e36529 (CONFIRM20_IDS.txt, role S's file) |
| IDS_SHA | the 20-item digest (sorted ids joined by LF), from C20_HANDBACK.json `items_sha256` |
| SIZES | the plan's `sizes` (3 machines: 2,2,3,2,2,3,3,3) |
| D_LAUNCH | the decision id recording the launch |
| D_SCORE | the decision id accepting the stand-in scoring route |

## Sizing (C1 measured; C2 measured added in step 1 when its runs are fetched)

C1 measured seconds a prompt: 328, 447 and 271 (remote time minus the 345 s base and 60 s an item, over the prompts).
The plan takes the slowest with a margin of 1.25, 560 s a prompt (design), and 1.3 times that, 728 s, for the hold, run
and item limits and the backstop. `--measured-run` adds each fetched C2 light run folder; a slower C2 figure moves the
design and ceiling up. 20 prompts, light items of at most 3, one wave (no machine waits on another), a smoke of 1 prompt
first.

| Machine | Prompts (light items) | Wall, design | Wall at 728 s | Hold | Cap USD | Run | Item | Reaper end |
|---|---|---|---|---|---|---|---|---|
| 3 machines: m1 | 7 (2+2+3) | 82.1 | 101.7 | 58 | 2.430 | 62 | 38 | 103.1 |
| 3 machines: m2 | 7 (2+2+3) | 82.1 | 101.7 | 58 | 2.430 | 62 | 38 | 103.1 |
| 3 machines: m3 | 6 (3+3) | 71.8 | 88.6 | 51 | 2.137 | 49 | 38 | 89.5 |
| 2 machines: m1, m2 each | 10 (2+2+3+3) | 111.1 | 139.1 | 77 | 3.226 | 99 | 38 | 140.2 |
| smoke | 1 (1) | 24.1 | 26.9 | 19 | 0.796 | 11 | 14 | 27.0 |

3 machines finish in 82 minutes (102 at the ceiling), backstop 107 minutes after the first launch; 2 machines finish
in 111 minutes (139), backstop 145. The plan chooses 3 when it fits the room, else 2, else none (exit 3, a SORU).
Recommended: 3 machines, about 29 minutes sooner for about 0.30 USD more expected spend (5.59 against 5.30).

## Money (printed by the plan from the guard at call time, never typed in)

room = ceiling - spend - running caps - 7.6 live reserve - 1 guard margin. The smoke needs its cap plus 0.7 of guard
reserves; the wave needs its caps plus reserves (0.2 a machine overrun plus the 0.5 storage share, as the plan prints)
inside the room left after the smoke's worst case (0.578).

| Reading | Ceiling | Room | Smoke 1.496 | 3-machine wave 7.949 | 2-machine wave 7.253 | Spend after the worst (3 machines) |
|---|---|---|---|---|---|---|
| 18:55, C2 smoke running (spend 733.54, caps 1.09) | 755 | 11.766 | fits | fits (11.188) | fits | 741.49 (749.09 with the live reserve) |
| 19:28, C2 wave running (spend 735.03, caps 7.80) | 755 | 3.598 | fits | over | over | none chosen, exit 3 |
| 19:28, the same | 765 (guard, D-1339) | 13.576 | fits | fits (12.998) | fits | 749.68 (757.28) |
| after C2's expected spend (about 741.1, no caps) | 755 | 5.3 | fits | over | over | none chosen, exit 3 |
| the same | 765 | 15.3 | fits | fits | fits | about 748.5 (about 756.1) |

The task's ceiling of 755 does not hold this run once C2 has spent what it is expected to: the plan prints
"chosen: none ... (a SORU under D-1334)". The guard's own ceiling is 765 (D-1339, in config/loop_spend_limits.json),
under which 3 machines fit. Step 1 is run with `--ceiling 765` only if the lead's records say D-1339 covers this run;
otherwise the plan's exit 3 is the SORU. Expected spend of the whole run: 0.578 smoke worst plus 5.592 expected wave,
about 6.2 USD (worst 7.4).

## Steps

### 0. Guard reading

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_launch.py" guard
```

### 1. Plan (after C2 passed its pass line and its runs are fetched)

Each `--measured-run` is one fetched dev36 C2 light run folder (light_run_summary.json and plan.json; exit 0 only).

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_plan.py" --ceiling 755 --measured-run "<USER_HOME>\local\shimmer-deployment\output\light_runs\ND36C2\C2_LIGHT_FOLDER" --out "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\PLAN.json"
```

Exit 3: neither layout fits; write the SORU (or run with `--ceiling 765` under D-1339, see Money). The printed `sizes`
go to steps 2 and 5.

### 2. Place the role S build (dry run first, then real)

```
certutil -hashfile "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\REQUEST_ROLE_S_C20_BUILD.md" SHA256
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\place_c20_build.py" --c2 ce57a0e1d8b229113a25f340c08db8f779a8d90a --variant benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json --config-file-sha256 9802a7ef731707172b41e4d43fb708c9787f67913f444f8e1b924d8047db8b9b --config-sha256 7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980 --ids-file-sha256 e751d7684a42a050ffdebac71fa8f4c3b663ebe202a69448f3c0900e71e36529 --sizes SIZES --smoke-items 1 --expect-build-sha256 BUILD_SHA --expect-request-sha256 REQUEST_SHA --dry-run
```

The same command without `--dry-run` places `C20_BUILD` (builder, bundle of fix/nd36-coherent2 at C2, request) in
`"<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S"`. Disk rule: footprint plus 1 GiB (D-1298, G-1430). The real
dry run on this laptop made a verified bundle of 68,781,612 bytes.

### 3. Role S start file, check, start

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\write_c20_build_start.py" --dry-run
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\write_c20_build_start.py"
```

Add `start_s_c20_build.cmd` to ALLOWED_STARTS.json and the matching allow rules for the `C20_BUILD` path to
role_settings_S.json, then:

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\tools\loop\role_start_check.py" "<USER_HOME>\local\shimmer-deployment\docs\loop\private\role_starts\start_s_c20_build.cmd"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\tools\loop\role_starter.py" start start_s_c20_build.cmd
```

### 4. Wait for the hand-back

`C20_DONE.json` appears last in `"<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20"`; a stop writes
`C20_BLOCKED.json`. The hand-back holds counts and digests: the 20-item digest, inside val40 true, the light items and
their prompt counts and SHA-256s, the config digests, the largest prompt in tokens.

```
cmd /c if exist "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20\C20_DONE.json" (echo done) else (echo not yet)
```

### 5. Stage

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_stage.py" --expect-ids-sha256 IDS_SHA --prereg "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\NEGATT4_CONFIRM20_PASS_LINE_20261203.md" --commit ce57a0e1d8b229113a25f340c08db8f779a8d90a --expect-config-sha256 7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980 --plan "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\PLAN.json"
```

Reads the staged folder back through light_run's own item_list with the bound reader; copies attempt 4's
passes_nval40.json (72e7077a) to L2. Prints counts and digests only.

### 6. Specs

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_specs.py" --commit ce57a0e1d8b229113a25f340c08db8f779a8d90a --decision D_LAUNCH --plan "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\PLAN.json" --out-dir "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\specs" --config-path benchmark/baselines/neg_advisor_prompt_att3base_coherent2.json --config-sha256 7aafa9e8c8a4cb38017b2be2d47fd8285bc65be22029acaf43d41fa21607e980
```

Refuses a plan whose caps do not fit the room at call time. Record the spec SHA-256s and the five pin digests in
DECISIONS.

### 7. Rule 32 smoke: 1 light item of 1 prompt, then the gate

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_launch.py" launch --machine smoke --decision D_LAUNCH
```

About 24 minutes (hold 19, cap 0.796). After its controller exits (`output\light_runs\NAT4C20_logs\smoke.log`), the
dev36 C2 gate, unchanged, over the fetched results:

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\nd36_c2\nd36c2_smoke.py" gate --results "<USER_HOME>\local\shimmer-deployment\output\light_runs\NAT4C20\SMOKE_LIGHT_FOLDER\results" --commit ce57a0e1d8b229113a25f340c08db8f779a8d90a --records "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\launches" --expect-prompts 1 --item s01
```

Exit 0 writes `SMOKE_GATE.json` (PASS for C2, schema nd36c2-smoke-gate-v1); the launcher refuses every wave machine
without it. Exit 1: stop, counts only.

### 8. The wave (one wave of 2 or 3, as planned)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_launch.py" wave --decision D_LAUNCH
```

Writes WAVE.json, starts the detached money backstop (107 minutes after the first launch for 3 machines) and prints its
by-hand and scheduled-task (ShimmerC20Backstop) lines. Each machine's state.json must show its spec's cap and deadline,
else it is ended at once and recorded refused (exit 3).

### 9. While it runs

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_launch.py" check-state --machine m1
```

A machine that never started gets the one relaunch (purpose c20-r, same items):

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_launch.py" relaunch --as m2 --decision D_LAUNCH
```

A machine that stops gets one infrastructure fix and a retry inside its cap (pass line). Fetch only after a
controller exits.

### 10. Decision on the scoring route (before step 11, before any C2 result is read)

Opus check of `T\c20_compose.py` and `T\c20_paired.py`, then the D_SCORE line (see the stand-in section).

### 11. Place the scoring request

```
certutil -hashfile "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\REQUEST_ROLE_S_C20_SCORE.md" SHA256
```

(and the same for c20_compose.py and c20_paired.py), then, with every fetched results folder of NAT4C20 (one
`--results` each; the smoke's s01 is not among the light items):

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\place_c20_score.py" --c2 ce57a0e1d8b229113a25f340c08db8f779a8d90a --ids-sha256 IDS_SHA --handback-sha256 HANDBACK_SHA --kept-sha256 KEPT_SHA --decision D_SCORE --results "<USER_HOME>\local\shimmer-deployment\output\light_runs\NAT4C20\M1_LIGHT_FOLDER\results" --results "<USER_HOME>\local\shimmer-deployment\output\light_runs\NAT4C20\M2_LIGHT_FOLDER\results" --results "<USER_HOME>\local\shimmer-deployment\output\light_runs\NAT4C20\M3_LIGHT_FOLDER\results" --smoke-gate "<USER_HOME>\local\shimmer-deployment\external\s05\NEGATT4_CONFIRM20\launches\SMOKE_GATE.json" --expect-items c01,c02,c03,c04,c05,c06,c07,c08 --expect-compose-sha256 COMPOSE_SHA --expect-paired-sha256 PAIRED_SHA --expect-request-sha256 SCORE_REQUEST_SHA --dry-run
```

HANDBACK_SHA is the SHA-256 of C20_HANDBACK.json; KEPT_SHA is `scoring_set.sha` in it (CONFIRM20_KEPT.json). The same
command without `--dry-run` copies each light item's nval40 pass folder byte for byte into
`_xfer\lead_to_S\gen\C20_SCORE\runs\<item>` with COPY_MANIFEST.json, and places the gate, the two tools and the filled
request. A light item with no pass folder is printed absent and its items count missing (rule 20). Then a role S start
file for C20_SCORE the same way as step 3.

What role S runs (REQUEST_ROLE_S_C20_SCORE.md): the health count on the 20 (v2val1_health.py unchanged with
`--kept-ids CONFIRM20_KEPT.json --expect-kept 20`; exit 1 is expected, as its cross-checks against the 40's floors do
not hold on 20, and the file is still written: information only); c20_compose.py make (MANIFEST_C2.json: QS = C2 on
the stand-in, QSR/B1/cloud stored; MANIFEST_STORED.json: attempt 4 as stored; SMOKE_GO_C20.json: attempt 4's smoke go
with QS from the C2 gate); the reading check; nat4_rows.py score on both manifests (`--items 20 --cloud-cut none --line
read-time`, the 20's health file, NEGATT4_BAR.json); nat4_budgeted_rows and budgeted_score on both; c20_paired.py
(Shimmer C2 minus stored QS on M1, M4, M10 and BA, paired BCa, 10,000 resamples, seed 20261203, after checking that
B1, QSR and cloud figures are equal across the two runs and that the pooled QS it recomputes equals the scorer's).
Counts and figures only, every line labelled as the pass line says.

### 12. Readers (rule 30)

A separate step on C2's reader route (two blind Opus, a third on disagreements), Shimmer C2 and stored attempt 4 QS.
Not built here.

## Proof on fixtures (no launch, no role start, no network)

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_plan.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_build.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_place.py" --real
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_stage.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_launch.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_place_score.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\test_c20_score.py"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-deployment\docs\loop\stages\drafts\negatt4_confirm20\c20_dryrun.py"
```

test_c20_score.py builds attempt 4 in miniature at 87541262 (22 items, two chunks, B1, QS, QSR passes on a fixture
backend, the score_r3 manifest), draws 20, runs C2 passes on a backend whose conflict labels differ, then composes,
scores both manifests with nat4_rows.py unchanged and runs the paired tool (the fixture replies carry no quotes, so
the quote gate keeps B1's answer everywhere and every arm's figure coincides; the proof is that C2's rows reach the
scorer and every step runs, not a non-zero difference); it also proves the refusals (a stand-in
that does not hold, a changed copy, a wrong digest) and that a missing light item counts its items missing.
c20_dryrun.py runs steps 1 to 8 in miniature on a fake light_run.py.
