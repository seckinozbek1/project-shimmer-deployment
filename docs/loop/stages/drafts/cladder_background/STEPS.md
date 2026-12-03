# CLadder with background: launch steps and the pre-registration draft (D-1339)

Written 3 December 2026 by a lead helper, before any "CLadder with background" text, sentence, reply or figure
exists. Nothing was launched, started, placed or pushed. No answer key, reply or item text was opened.

Version label in every table, file name and DECISIONS line: **"CLadder with background"**. The registered
reading keeps its own label, **"graph withheld"**, and its figures as registered (D-1336 wording: "graph
withheld: 84 of 144 items not decidable from the input"). The two never share a row.

## 0. What is built (code, on the helper's branch)

| File | What |
|---|---|
| `benchmark/adapters/cladder/background.py` (SHA-256 LF `16c9f69f90a4ea679a3d05ffe46f9bdd4bf9716f7a253552dc9dffa154763151`, after the two Opus checks' fixes B1 to B3 and B7; the first version `35dffee6...` is not placed) | `derive --background off\|on` (off by default, writes nothing), `review`, `review-count` |
| `scripts/cladder_background_checks.py` | 8 proofs, each neutralise, fail, restore, pass |
| `docs/loop/stages/drafts/cladder_background/place_cladder_bg.py` | the placement script (step 1), dry run first |
| `scripts/verify_session1.py` | check 848 (CLADDER-BACKGROUND-A) |
| `CLAUDE.md`, `docs/CLAUDE_REFERENCE.md#cladder-background-a` | the one-line rule and its full text |
| `docs/loop/stages/drafts/cladder_background/REQUEST_ROLE_B_CLADDER_BACKGROUND.md` | the role B request, two phases |

Why a new module and not an edit of `adapter.py`: `adapter.py` is in the freeze table of
`CAUSAL_PROBE_PLAN.md` section 9 (`31b4e91f...`), held by check 823, and role B's pinned leakage check
(`tools/loop/causal_b_check.py`, `0609249b...`) runs `benchmark/adapters/cladder/adapter.py leakage` with no build
options. Editing the adapter would break the freeze and the registered build's byte identity, and a build option
would never reach the pinned check. So `background.py` writes a derived release file whose `given_info` holds the
rendered sentence, one line feed, then the record's own `given_info`; the frozen adapter builds it, and the same
file is the sealed leakage input, so the text fingerprinted is the text built. Off, nothing is written and the
registered input is built as before.

Opaque item ids are the same as in the registered build (same benchmark name, same source ids), so the 60
text-decided items and the 84 graph-kind items can be compared with the registered reading, only in separate
tables. Every file of the new version lives in its own folder with its own digest; no tool reads both versions'
rows into one table.

## 1. Order (each step starts as soon as the one before it is done; BACK-TO-BACK-A)

| # | Step | Who | Tool | Expected minutes | Expected USD (cap) |
|---|---|---|---|---|---|
| 1 | Placement: commit on backup-private; git bundle of the helper's commit with prerequisite `c5c18f93` into `_xfer\lead_to_B\cladder_background\`; `B_INPUTS.json`; the request (notes cut); two start files | lead | `git bundle create`, `git bundle verify`, `place_common.live_request`, `role_start_check.py` | 10 to 15 | 0 |
| 2 | Role B phase 1: code store, (a) metadata file and SHA-256, (b) leakage review of every distinct sentence, (c) derived input and bundles twice, digest, (d) seal | role B | `background.py review`, `review-count`, `derive`, `adapter.py build` | 45 to 75 (the review reads every distinct sentence by hand) | 0 |
| 2s | STOP point: any flagged sentence, any refusal, any count off its expected value | role B, then lead | `BCLADDER_BG_DONE.json` status `stopped` | | SORU to Seckin |
| 3 | Fingerprint and leakage proof: reuse-mode launch of the leakage job on role B's sealed input, one A10, job `causal-bgcheck-20261203`, store `causal-leak2-20261202` reused (digests `546092a1...`, `040bc4c3...`), bound commit on backup-private holding `causal_b_check.py` `0609249b...` | lead | `tools/loop/suite_launch.py` leakage-digest kind running `tools/loop/leakage_job.py` with `roleb` true and `reuse` set, as D-1256 | 25 to 35 billed | 0.54 expected (D-1256 result: 25 billed minutes, 0.54 USD, about 16.5 minutes of job time); guard 1.68; cap 1.29 at 60 minutes |
| 4 | Role B phase 2: read the sealed results, counts only; STOP on any flagged document | role B | as R2 step 4c, nothing excluded | 15 to 20 | 0 |
| 5 | Prompts and staging for the rerun: B1 form and the fix2 fields form from the "CLadder with background" bundles, the 144 registered ids in the registered order, one staged folder per item holding both prompts (one model load answers both) | role B (separate request, written when the fix2 pins are final) | `causal_probe.py build` with the fix2 config of D-1336 (`causal_probe_prompt_fix2.json` at 39df12bf); `external/s05/CAUSAL_B1/causal_b1_stage.py` with a new subset file | 30 to 40 | 0 |
| 6 | Rule 32 smoke: 4 real items (2 B1 and 2 fields prompts, rungs 1 and 3, one text-decided and one graph kind), same prompts, A10; gate thresholds 0 | lead | `tools/loop/light_run.py`, `tools/loop/smoke_gate.py`, `fields_form_counts.py` | 15 to 20 billed | 0.35 to 0.45 (cap 1.10) |
| 7 | B1 and E fix2 on all 144 CLadder items, one replay pass a machine answering both forms, 4 A10: 3 machines, then the fourth 60 s later (rule 27), never more than 5 loop machines in total with the other runs (D-1232 as raised); about 36 items a machine | lead | `tools/loop/light_run.py` with the causal passes file | 40 to 50 a machine, wall about 50 | 3.4 to 3.9 (4 x 1.29 at a 60-minute hold = 5.16 cap) |
| 8 | QS composed (Python, `scripts/shimmer_system.py compose_rows`, unchanged); role C scores once on the criteria of section 2, the completeness check first (rule 28) | role C | the frozen judge and adapters' scorer; the rows adapter of the prereg; a completeness check script inside the scoring runner | 30 to 40 | 0 |
| 9 | Blind reading of "reasonable rationale" (rules 29 and 30): two blind Opus readers, a third Opus on disagreements, majority of three (Opus for Fable under G-1517) | role C sessions | the C1 reading route of D-1337 | 30 to 45 | 0 (Claude sessions) |

Totals: expected about 4.3 to 4.9 USD, caps about 7.6 USD; end to end about 3.5 to 4.5 hours from placement if
each step starts at once. All inside the 765 USD limit (D-1339) only if the guard reading at each launch fits with
the live-session reserve kept; the guard decides at call time (`config/loop_spend_limits.json`).

Minutes and USD sources: step 3 from D-1256 and its 00:35 result line (the reuse-mode causal check); step 6 from
the 18:19 constrained smoke (10 prompts, remote 749 s) and the C2 smoke cap (1.089, D-1338); step 7 from the B1 pass
(02:12 result: 269 prompts, two machines, total 1,761 and 1,661 s) and the causal fix1 speed line (D-1333 result:
0.97 minutes and 0.021 USD a fields prompt), at the A10's 1.29 USD an hour.

Not the EMBED-ROUTE-A replay pass: the causal leakage route is the suite_launch leakage kind in reuse mode (D-1166,
D-1256). The lead-side digests (training rows, FinDVer reports) do not change, so they are reused; the new
fingerprints are the changed documents' own, made on the instance by the pinned check (exact text, 8-word runs and
bge-m3 vectors on the A10's GPU, D-400 holds). No new lead-side digest and no laptop embedding.

## 2. Pre-registration (written before any "CLadder with background" text, reply or figure)

Status: FINAL, 2026-12-03 19:14 +0300 (from the clock), after two blind Opus checks (GO WITH FIXES; fixes A1 to
A10, B8 to B11 applied here). Nothing below changes after any "CLadder with background" reply exists; a change is
a dated addendum with its reason.

**Kind of reading.** Development. The fields arm's prompt (fix2) was chosen after the registered results on these
same items were seen; every table carries "development reading; selected on these test sets after their results
were seen". Set name: "CLadder v1 balanced, no split, 144 of 432". Version label: "CLadder with background".

**Items.** The 144 CLadder ids of the registered local arms (the cloud subset's CLadder part, D-1262), unchanged in
ids and order. The input differs from the registered one only by the background sentence placed first.

**Arms (names in every table).** "bare model (B1), CLadder with background"; "engine alone (E fix2), CLadder with
background, development"; "quote-checked Shimmer (QS), CLadder with background" (E fix2 composed with B1 by the
D-1150 rule, `compose_rows` and `causal_quote_gate.py` `d60de2f8` unchanged; the CLadder quote check reads the
question text's numbers, and the background holds none if step 2's review counted 0 sentences with digits; otherwise
the count is printed beside QS). System arm note as registered: "system arm: causal engine; pipeline not run on
these sets". E fix2 has no registered figure: the registered figures copied into the separate tables below are B1's
and QS's only (B9), and every figure that rests on fix2 (E, QS) carries the development label.

**Figures, every arm (rule 20: every arm gets every figure; a refusal, undecided or unreadable answer counts
wrong).**

1. Accuracy over the 144, with n correct.
2. Floors, from role C's counts of the gold labels (never from a reply): the yes and no counts; the "always yes"
   floor (yes share) and the "always no" floor (no share); the majority floor is the larger. Given for the 144, for
   the 60 row, for the 84 row and for each query type (A4, B8). An arm at or below the majority floor of a row is
   said so in words beside it.
3. C, W, A, F over N per arm (rule 21), with BA = C/(N - min(A, 0.05N)) and the prereg's companions beside it
   (`budgeted_score.py` `a668d50f`, seed 20261202).
4. Form faults (E): the `fields_form_counts.py` classes (unreadable, missing key, cut, wrong form, dead end), counts
   and rate over the 144. B1: unreadable and empty counts (EMPTY-TAG-A).
5. Refusals by reason: E's engine refusals counted per reason code, genuine refusals apart from form refusals (the
   D-1328 split); B1's `undecided` count; QS's share of labels taken from B1 (refusal fallback, disagreement taken,
   disagreement kept), by `build_quote_arm`'s own counts.
6. The 60 text-decided items apart (marginal 16, correlation 16, exp_away 16, det-counterfactual 12): per arm
   accuracy, C, W, A, F, with the floors of item 2. The registered "graph withheld" figures of the same 60 items
   (B1 and QS only) are copied into a separate table under their own label, with their record's line reference.
   The two versions are compared only in separate tables: no difference is computed as a result and no test is run
   across them.
7. The 84 graph-kind items as a separate row (ate 16, ett 12, nde 12, nie 12, collider_bias 16, backadj 16): per arm
   accuracy, C, W, A, F, the floors of item 2, and one descriptive line per kind (n, each arm's correct count, the
   kind's floors). The registered "graph withheld" figures of the same 84 (B1 and QS only) are copied into their own
   labelled table with their line reference, as for the 60 (A2). Note, written now (D-1340): "a rise on the 84 is
   noted as first evidence, development reading". Descriptive, no test.
8. No McNemar p and no outcome word ("met", "not met") for this reading (A3).
9. Reasonable rationale (rules 29 and 30): a blind reading per arm (two blind Opus readers, a third Opus on
   disagreements, majority of three; Opus for Fable under G-1517), counts per arm only (reasonable, not
   reasonable, no rationale), each reader blind to the arm and to the version.

**Completeness and raw records (rule 28).** Every one of the 144 items has a raw reply record per arm, or is counted
F with its reason. Role C's scoring runner runs a completeness check script first (one record per item and arm, each
record's prompt digest equal to the staged prompt's, no item twice); a failed check means no figure is computed.

**Reduced N (B10).** If items are dropped (operator's choice after a flagged sentence or document, section 4 point
1), every table carries a reduced-N line ("n of 144, k dropped: reason"), and the floors, the 60 row and the 84 row
are recomputed on the kept items. Nothing is redrawn.

**Fixed lines beside every figure.** The version label; "development reading; selected on these test sets after
their results were seen"; the leakage line from step 4 ("leakage proof, CLadder with background: n of 432 flagged,
m of 144", counts only); the pretraining line as registered (whether the public text was in the base model's
pretraining is not shown by any test here); "incomplete: n of 144" when an arm lacks items (no other change). The
factor line (B11), a sentence only and no figures: "B1 here differs from the registered B1 in the input alone (the
background sentence); the model, the prompt template, the decoding and the machine kind (A10) are the same." E fix2
against B1 differs in prompt and computation at once (JOINT, never attributed to Python alone).

**Retry and late items.** The registered R1 and R6 rules (rules 13 and 21): an item stopped by the item time limit
or never started is run once more unchanged; a prompt with no reply counts F and wrong.

**Smoke gate (rule 32, before step 7).** The 4 smoke prompts through the bound parser and the completeness spec.
Form faults (empty, unreadable, cut, missing field, wrong form): threshold 0, any one stops the launch. Genuine
refusals (the engine's identification refusal on well-formed fields, counted apart from form faults by D-1328 and the
18:19 smoke decision): threshold 1 of the 2 fields prompts; 2 of 2 stops the launch (A5). Counts only.

**Machines (rule 27, A8).** Step 7 runs 3 A10, then the fourth 60 s later; never more than 5 loop machines in total
with the other runs at the same time (the guard's `max_running_machines` refuses beyond its figure).

**Money (A10).** One line, read at each launch time: guard spend reading + 7.6 USD live-session reserve + the caps
of every running machine + this launch's caps must be at most 765 USD. The guard decides; a refusal is a stop.

**Stop rules (A9), for step 7 and for scoring.** Any of these ends the step where it stands: a cap reached or a
guard refusal; a machine fault (no capacity, a lost machine, a remote exit other than 0 not cured by the one R1
retry); the operator's stop; a failed completeness check. Each outcome is recorded in DECISIONS with its counts and
timings; the items not done count F under rule 20; nothing is redrawn and no item is swapped.

**Who scores.** Role C, once, after step 7; the lead reads role C's builder-safe counts only. The result goes to the
causal issue and one Bilgi line in FOR_SECKIN, under the version label.

## 3. Start files (written at placement, CRLF, `role_start_check.py` PASS before use)

`start_b_cladder_bg_seal.cmd` and `start_b_cladder_bg_finish.cmd`, the R2 frame (`start_b_causal_r2_seal.cmd`,
`df982e7e...`) with: the request path `..\_xfer\lead_to_B\cladder_background\REQUEST_ROLE_B_CLADDER_BACKGROUND.md`;
guards: request, `B_INPUTS.json` and `shimmer_cladder_bg.bundle` present, `..\_xfer\B_to_seals` present,
`..\_handoff\BCLADDER_BG_SEALED.json` absent and `..\_handoff\BCLADDER_BG_DONE.json` absent (seal); for finish,
`BCLADDER_BG_SEALED.json`, `..\_xfer\lead_to_B\cladder_background_leakage\roleb_results.tar.gz` and
`RESULTS_SHA256.txt` present, `BCLADDER_BG_DONE.json` absent; add-dirs `_handoff`, `_xfer\lead_to_B`,
`_xfer\B_to_seals`; output stems `B_CLADDER_BG_SEAL` and `B_CLADDER_BG_FINISH`; `--model opus --effort high` (the
review reads sentences against keys; lead order) with `CLAUDE_CODE_EFFORT_LEVEL=high`. Each name a separate entry
in `ALLOWED_STARTS.json`.

## 4. Open points for the lead or the operator

1. A flagged background sentence (step 2) or a flagged document (step 4) stops the line. The choices then are the
   operator's: drop the flagged items and report a smaller N under the same label, or do not run "CLadder with
   background". Nothing is redrawn.
2. The metadata file's field names are not known until role B reads them (no row has been opened lead-side). If
   they are not `model_id` and `background`, role B stops with the names and `background.py`'s two constants are
   changed in a new commit (with check 848 run again), never by guess.
3. Step 5 needs its own request once the fix2 package's pins (prompt config digest, constrained contract commit
   39df12bf or its successor) are final; its new subset file replaces `causal_cloud_b1_subset.json` for this
   reading only, since the stager holds every subset prompt to the full file's prompt of its id.
4. Spend: expected about 4.3 to 4.9 USD, caps about 7.6, inside the 765 USD limit if the guard reading fits at each
   launch with the live-session reserve kept; the dev36 C2 and any attempt-4 confirmation run share that room.
