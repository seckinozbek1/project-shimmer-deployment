# Causal probe, local arms: pre-registration (FINAL pending two Opus checks, 3 December 2026)

Status: FINAL pending two Opus checks (slots filled 3 December 2026 by a lead helper from records, D-1265; see
"Slots filled on 3 December 2026" at the end). It becomes FINAL when the two blind Opus checks are answered and
recorded in DECISIONS; nothing launches before that. Written 2026-12-02 by a lead helper under D-1162 (items 2 and 3) from the plan
`docs/loop/stages/CAUSAL_PROBE_PLAN.md` (D-S78) and the beta pre-registration
`docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md` (cloud reference column, FINAL 30 Nov). Modelled on
`docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md`. No item of either set has been read by anyone, no
local call has been made, and no result word is used for any outcome. Every slot marked TO_FILL is filled and
the two blind Opus reviews are answered before the status becomes FINAL; nothing launches before that.

Where this file and the plan differ, this file wins on: the item set (section 3), the arms and their names
(section 4), the scoring rules added by rules 20 and 21 (section 5), and the machines and cost (sections 6
and 7). Everything else of the plan (adapters, prompt forms, engine, judge, scorer, roles B, C and V, the
leakage proof) is unchanged.

## 1. The question

Does quote-checked Shimmer (the D-1150 system on these sets, section 4) answer CLadder and Corr2Cause
questions better than the bare open model alone, on the same questions, with the same model, load, decoding
policy and allowance, with the cloud reference beside both (Seckin 12:43, G-20261202-1245: three arms, rented
machines, the same items, rule 21 scoring)?

Framing (G-20261202-1201): this is a beta item Seckin moved in on 30 Nov; it is not the main success measure
(negotiation is). It is read once; nothing is tuned on it.

## 2. Model and path

- One model and one checkpoint for both arms, resolved at run time by `bare_model.resolve_reader` (profile
  `local`, model mode final): the producer's pinned base model from `config/final_models.json`, checkpoint
  `base` (plan section 3). No model id is written here; the run records what it resolved.
- Path: the light path (rule 8, `tools/loop/light_run.py`), one B1 replay pass per machine holding both
  prompt forms (B1 form and fields form) on one model load, through the replay dispatch merged with
  lane/causal-beta (`benchmark/baselines/replay_prompts.py`). Under QUOTE-CHECKED-A a one-arm light run names
  `--component`; the reason given is "causal local arms, G-20261202-1245; the system arm is the causal engine, see section 4".
- Commit: `7eef5b613071e6c2e9a58d33a22da802c99986c4` for the B1 pass (the lead branch commit carrying the
  lane/causal-beta merge, cd99d79b an ancestor; the first parent of the fix merge e7c0b888, so the last bound
  commit before any fix merge, D-1247 point 3; on backup-private/lead/night-20261119); the Shimmer pass's commit is
  named at its own launch (D-1247 point 3). Pin and install lock: `external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json`
  SHA-256 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3 and `external/s05/LIGHT_RUN/install.lock`
  SHA-256 2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38 (the light path's current pin, as AL1
  and ND36). Light path: `tools/loop/light_run.py` is fd87235d... at 7eef5b61 and a7c40f85... at the lead tip
  2c77fe86 (the bound-reader commits 8602a7a1 and 76d4eec3, D-1261); the run uses the tip's light_run.py and the
  difference is recorded in the launch decision. `tools/loop/light_remote.py` 749f25de... is unchanged.
- Hardware: A10 for both arms and both sets, named in the report.

## 3. Items

The same 294 questions as the cloud reference column (beta pre-registration section (b)): CLadder 144 of
the 432 drawn (48 per rung; CLadder v1 balanced, no split) and Corr2Cause 150 of the 300 drawn (25 per class; Corr2Cause v2 release development file (data_v2/data_2class/dev.csv, a9707b62...)), built by
role B in its causal prompts session (REQUEST_ROLE_B_CAUSAL_PROMPTS, D-1162) after the leakage proof. The
local arms run on exactly those question ids, so the cloud figures, when they exist, sit beside the local
figures on the same items. Reported as "144 of 432" and "150 of 300", never as complete sets.

- Local prompts files (role B, BCAUSAL_DONE.json 00:42 and B_SIZES_CAUSAL.json; CAUSAL_MANIFEST.json SHA-256
  7ef8387111a7b808ae13cdc28535cac795ad0db922e6a1424e692b2213d743ad): `causal_probe_prompts_cladder.json`
  c70468d4390ce104dbef4b0c8a46e844d17e24a42171305edb0d2de0ab1c06f6 (432 items, 864 prompts, both forms) and
  `causal_probe_prompts_corr2cause.json` c232ada9b3899c62e3595b98659e18ac921f08cfc599673f2a3fc6a5b191507d (250
  items, 500 prompts, both forms); the question ids are those of the cloud subset `causal_cloud_b1_subset.json`
  725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02 (269 B1 prompts: CLadder 144, Corr2Cause 125;
  D-1262), whose B1 prompts are the B1 form of those files, held equal to them prompt by prompt. The restriction
  script: `external/s05/CAUSAL_B1/causal_b1_stage.py` (SHA-256 in the slot list at the end), run by role B: it
  takes the subset's question order, holds every subset prompt to the full file's prompt of its id, and stages one
  form per pass (b1 for the B1 pass, fields for the Shimmer pass, both when B1 runs again; D-1247 point 8). Role
  B's own subset scripts (`make_cloud_subset.py`, `filter_cloud_subset.py`) are pinned by SHA-256 in
  CAUSAL_MANIFEST.json and CAUSAL_CLOUD_SUBSET_MANIFEST.json (01a451ea...), which the lead does not open.
- The draw, sub-draw and file order are the beta pre-registration's, unchanged.

## 4. Arms (names used in every table)

| Arm | What | Name in every table |
|---|---|---|
| B1 | the bare model, the plan's B1 prompt form (section 4.1), one call per question | bare model (B1) |
| E | the fields form (plan section 4.2), the engine's computed answer; a refusal or an unparsed reply is no answer | engine alone |
| QS | quote-checked Shimmer: E composed with B1 by the D-1150 rule (below) | quote-checked Shimmer |
| cloud | role R's cloud reference column, if read by the read time | cloud reference (stored) |

How quote-checked Shimmer is defined on these sets (G-20261202-1245, D-1150, QUOTE-CHECKED-A):

- The composition is `scripts/shimmer_system.py` `compose_rows`, which runs `benchmark/baselines/quote_read.py`
  `build_quote_arm` unchanged and held to its declared SHA-256 (dab9b6f4). No second copy of the rule exists.
  Per question: the system arm unreadable gives B1's label; the system arm and B1 disagreeing gives the system
  arm's label when its quote check passes, else B1's; otherwise the system arm's label.
- The system arm is E, the causal engine's answer from the fields the model filled (the plan's Shimmer way).
  This departs from the literal D-1150 form, where the system arm is B3 (the pipeline): the pipeline has no
  causal step, so B3 on a causal question is a document review, not the engine. Running B3 on the 294 questions
  as well would cost about 294 x 208 s, about 17 machine hours, about 22 USD expected and 29 at guard figures,
  which does not fit under the 750 USD limit beside attempt 4 and the active-learning round. The departure is
  named in every table's note: "system arm: causal engine; pipeline not run on these sets".
- The engine-refusal fallback lives inside that rule: an engine refusal (any reason code) or an unparsed fields
  reply is the system arm's unreadable case, so the question takes B1's label; with B1 also unreadable it is F.
- The quote gate's counterpart: quote_read's gate checks that a finding's quote is found in the document; the
  engine writes no finding and no quote, so the check is applied to the spans the model copied into the
  fields, in Python, by `benchmark/baselines/causal_quote_gate.py` (SHA-256 d60de2f86cde83470ec9b45d4108985ad66af91fae8743f66c0ebac31d7414b9; proofs
  `scripts/causal_quote_gate_checks.py` 75c0b449, 9 cases, the number check and the word check each neutralised and
  caught, then restored):
  - CLadder: every stated quantity's probability appears in the question text as a number (a percentage read
    as p x 100, or a decimal from 0 to 1) to 4 decimal places. The model's variable names are its own and are
    not checked. A question whose fields hold no quantity (deterministic equations only) has no checkable span:
    the check does not pass, so a disagreement takes B1's label.
  - Corr2Cause: every variable name and every statement's names appear as words in the premise, and the
    hypothesis's two names appear in the hypothesis text. No variable: the check does not pass.
  A check that does not pass only ever sends a disagreement to B1, never the reverse.
- The share of QS labels taken from B1 (by build_quote_arm's own counts: refusal fallback, disagreement taken,
  disagreement kept) is reported beside every QS figure, as D-1158 asks for negotiation.
- The selection line: "selected on these test sets" (D-1150) is carried, since the system was chosen on other
  sets' results; the causal sets, CLadder v1 balanced, no split and Corr2Cause v2 release development file (data_v2/data_2class/dev.csv, a9707b62...), were never read.
- QS is the headline arm; E is shown beside it (the engine's own contribution); B1 is the comparator.
- Factor record (plan section 4.2, D-S82): E and B1 differ in prompt and computation at once; QS mixes them by
  the D-1150 rule. A difference is reported as JOINT, never attributed to Python alone.

## 5. Scoring, fixed before any number

Role C scores once (plan section 5, `CAUSAL_PROBE_ROLE_C.md`), with the frozen `causal_probe.py judge` and the
adapters' scorer. The lead reads role C's builder-safe summary only.

Primary comparison, one per set, QS against B1 on the same questions:

- CLadder: accuracy (yes or no correct over all 144; a refusal, undecided or unreadable answer counts wrong),
  exact two-sided McNemar at alpha 0.05. Met when QS is right on more questions and p is at most 0.05.
- Corr2Cause: F1 of the valid class, QS minus B1, paired bootstrap 95 percent interval (items resampled
  together, 10,000 resamples, seed 20261108, percentile). Met when the low end is above zero. A reply that is
  neither valid nor invalid (a refusal, undecided, unreadable) is scored as the wrong class for its item (invalid
  when the gold label is valid, valid when it is invalid), for F1 and McNemar alike (rule 20). In a resample
  where an arm's F1 is 0/0 (no valid gold and no valid prediction) that F1 is 0, and the number of resamples
  this applied to is printed beside the interval, per arm.
- Corr2Cause figures, which is primary: the as-drawn figure above (the 125, five strata of 25) is primary.
  Secondary, beside it: the same F1 and accuracy reweighted to the file's stratum mix (B_SIZES_CAUSAL.json:
  direct (parent or child) 753, non-parent ancestor 370, non-child descendant 384, has_collider 378,
  has_confounder 378, of 2,263), each item weighted by its stratum's file share over its drawn share, no test.
  Descriptive, no test: one line per stratum with n, the label counts (valid, invalid) and each arm's accuracy.
  The parent stratum is labelled "direct (parent or child)" in every table (D-1240).
- Class balance and floors, written before any figure (G-20261202-1358): beside every Corr2Cause figure, per arm,
  accuracy, precision and recall of the valid class, and the label counts of the 150 (valid, invalid). Two
  floors are printed beside them, computed from those counts by the scorer, never from a reply: the
  majority-class floor ("always invalid": accuracy = invalid share, valid-class F1 = 0) and the
  "always valid" floor (accuracy = valid share, F1 = 2p/(1+p), p the valid share). The floors use the same
  rule as the arms: a non-answer would be the wrong class for its item, and F1 0/0 is 0. An arm's accuracy at or below
  the majority floor is stated as such in words beside it. CLadder gets the same line: its yes and no counts of
  the 144 and the majority floor (the larger share). The counts come from role C's scoring summary; the lead
  never opens the labels.
- Outcome words, written now: "met" or "not met" per set, and nothing else. A set whose two arms do not hold
  all its questions gets "incomplete: n of N" and no word (plan section 5, `compare.complete`).
- Power, said in advance: on 144 CLadder questions a McNemar test needs roughly a 10-point accuracy gap with
  the usual discordance to reach p 0.05; on 150 Corr2Cause questions with few valid items the F1 interval
  will be wide. "Not met" here does not mean "no difference".

Secondary, Holm-adjusted together: the exact McNemar test per CLadder rung (three), and Corr2Cause's McNemar
on per-item correctness. E against B1 on the same tests is shown, labelled secondary, outside the Holm family.

Rule 20 (every arm gets a number): B1, E and QS each get every figure; unanswered counts wrong; the gate or
completeness line is stated beside a figure, never in its place.

Rule 21 (budgeted accuracy, D-1144, D-1146) beside the paper metrics, never in their place:

- Per arm: C, W, A, F over N. A is B1's `undecided` label (the plan's undecided label is the arms' shared
  not-sure form: the adapters read `undecided` as ABSTAIN (cladder and corr2cause `b1_labels`), and "abstain" is
  in `budgeted_score.py` NOT_SURE_FORMS, version 2026-12-02.1). F is an unreadable reply or one at the
  allowance. For E, an engine refusal with parsed fields is A and an unparsed reply is F (the plan's
  "reading failure and identification refusal never mixed"). For QS, A and F are what the arm it took the
  answer from gave.
- BA = C/(N - min(A, 0.05N)), with coverage, selective accuracy, escalation rate, strict accuracy, effective
  reliability and the F rate beside it; `benchmark/baselines/budgeted_score.py` (a668d50f), seed 20261202,
  sensitivity at 0, 5 and 10 percent.
- Up to 30 excess abstentions per arm per set go to the blind batch for the AI panel (rule 21 addendum,
  D-1149); until answered, Team uses the gold label marked "human answer = gold label (upper bound)".
- Rows adapter from role C's judged rows to budgeted rows: not a launch slot. It is built, with fixture checks
  (a neutralised fail and a restored pass), and its file and SHA-256 recorded in DECISIONS before role C scores,
  which is after the Shimmer pass (D-1247 point 6); no B1 pass input depends on it. Section 10 item 3.

Published figures (plan section 6) and the cloud column are shown beside, labelled, never as a comparison
won or lost.

## 6. Machines and time (light path, A10 at 1.29 USD an hour)

- Calls: 294 B1 + 294 fields = 588. Seconds a call: 12 measured on the A10 for long-prompt B1 and B3 calls
  (plan section 7, L4a), 15 forecast as the upper side.
- Two A10 machines, 65 s apart, questions dealt in turn in file order (each machine holds about half of each
  set): 294 calls a machine, 3,528 to 4,410 s of calls plus about 490 s setup, about 67 to 82 minutes remote,
  about 75 to 90 minutes billed a machine.
- Read time: T0 plus 120 minutes, T0 being the first launch's time, written in DECISIONS with the forecast
  line before the launch and never moved (D-1138 lesson). Questions unfinished at the read time keep running
  and are read on their own line under the same rules (rule 13).
- Start files (one per pass, D-1247 point 7): `docs/loop/private/role_starts/start_causal_b1_launch.cmd` for the
  B1 pass (m1, then m2 65 s after m1's launch_intent line) and `start_causal_shimmer_launch.cmd` for the Shimmer
  pass; each written at its launch, CRLF, its SHA-256 in the forecast line. The staging is role B's own start
  file `start_b_causal_b1_stage.cmd` (role_start_check PASS before use).

## 7. Cost forecast and cap

| Step | Machines | Forecast USD | Guard forecast | Cap USD |
|---|---|---|---|---|
| Causal local arms, 294 questions, two prompt forms | 2 | 3.2 to 3.9 | about 4.4 to 5.0 (2 x 90 to 100 hold minutes x 1.29 x 1.3) | 5.00 |

- The hard limit is 750 USD (D-1164); per-step pre-approval is in `config/loop_spend_limits.json`, read at
  call time. The forecast line (step, machines, forecast, cap) goes into DECISIONS before the launch.
- No API spend: the cloud column is role R's separate, already approved run.

## 8. Order and prerequisites

1. lane/causal-beta merged into the lead branch with its checks renumbered 822 and 823 (D-1162).
2. The two leakage fingerprint files rebuilt on a rented machine (D-1162, G-20261202-1238b: nothing heavy on
   the laptop) and role B's leakage proof passed.
3. Role B's causal prompts session handed back (prompts files and their SHA-256).
4. The TO_FILL slots above filled; two blind Opus reviews answered; status FINAL.
5. Launch; read at the read time; role C scores; the lead records the figures.

## 9. Who scores

Role C, once, as plan section 5. The lead takes figures only from role C's hand-back. The result and lesson go
to the causal issue and one Bilgi line in FOR_SECKIN.

## 10. Build list before FINAL (each with fixture checks, neutralised fail and restored pass)

1. Done: `benchmark/baselines/causal_quote_gate.py` and `scripts/causal_quote_gate_checks.py` (section 4).
2. To build: a staging tool that turns role B's two prompts files (both forms, restricted to the 294 ids) into
   the light path's per-question staged folders (`<id>/b1/replay_prompts.json` holding the B1 prompt and the
   fields prompt, so one replay pass on one model load answers both), held to role B's digests, never reading
   an answer key; and the `--b1-passes` file for the causal replay form. Needs role B's real prompts files to be
   proved on; a fixture built from the adapters' invented fixtures first.
3. To build: the rows adapter from role C's judged rows to `{rows, empty}` for causal_quote_gate.compose and to
   budgeted rows for budgeted_score.py, carrying the engine's refusal flag and the fields for the quote check
   (role C side: it alone reads replies and keys).
4. To check: that the light path's pin carries what the causal replay needs (the producer base model is the
   B1 model already; the replay dispatch is merged; no new wheel expected).
5. A gate number for `causal_quote_gate_checks.py` when the gate is next run off the laptop.

## Amendment of 2 December 2026 (D-1240), by reference to the beta prereg section (i)

Section 3's wording changes: 'Corr2Cause development split 150 of the 300 drawn (25 per class)' reads 'Corr2Cause v2 development file 150 of the 250 drawn (30 per stratum, five strata, beta prereg section (i))', and '150 of 300' reads '150 of 250'. Lines 107 and 117 (the 150's label counts and interval) stand. The 294 questions, the two prompt forms and the costs are unchanged.

## Amendment of 2 December 2026, 23:50 +0300 (D-1247, by reference)

The Shimmer arm (E and QS) waits for the new Shimmer fix (D-1245); B1 and the cloud arm go on as planned. Full text, in force: docs/loop/stages/drafts/CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md, SHA-256 fbf54ca3607695125976b2f2a82ebc89df9db50171aa15278be7827bc730bbe2. Written before any causal result; two Opus checks.

## Note of 3 December 2026 (D-1262): counts as drawn

Written before any causal reply or figure. Role B drew CLadder 432 (144 per rung) and Corr2Cause 250 (five
strata of 50; the v2 development file holds no child-class record), prompts 864 and 500, and the cloud subset 269
(CLadder 144, Corr2Cause 125, 25 per stratum over five strata). D-1262: these counts stand, the prereg's sizes read
"up to". Wherever sections 3 to 7 and the D-1247 addendum say 294 questions, read 269; "150 of 250" reads "125 of
250"; the label counts and floors of section 5 are over the 125. The B1 pass is 269 calls on 2 A10 (m1 about 135,
m2 about 134, three staged items each, as the stager prints); its caps are 2 x 2.474 = 4.95 USD (hold 59 minutes),
at or under the step cap 5.00 (D-1247 point 7), expected 1.9 to 2.4 USD; the Shimmer pass keeps its own cap 5.00.
Reported as "144 of 432" and "125 of 250".

## Slots filled on 3 December 2026 (lead helper, D-1265)

| Slot | Filled with | Source |
|---|---|---|
| Status (line 1) | FINAL pending two Opus checks | D-1265 |
| Commit (section 2) | 7eef5b613071e6c2e9a58d33a22da802c99986c4, B1 pass only | D-1247 point 3; launch steps draft section 3; `git merge-base` (cd99d79b ancestor), `git branch -r --contains` |
| Pin, install lock (section 2) | pin_bcv_e9cccd28.json 56eedc87..., install.lock 2e585327... | hashed 3 Dec; launch steps section 1 |
| Light path blobs | light_run.py fd87235d... at 7eef5b61 and a7c40f85... at HEAD 2c77fe86 (bound-reader commits 8602a7a1 and 76d4eec3, D-1261), the difference recorded in the launch decision; light_remote.py 749f25de... unchanged | `git show 7eef5b61:` and `git show 2c77fe86:` hashed |
| Path files at the commit (the nine blobs are the same at 7eef5b61 and at the tip 2c77fe86) | causal_probe.py 51f4a3d2, replay_prompts.py 4bd507c3, bare_model.py 98bf35e6, b1_prompt.json 1ae97a76, causal_probe_prompt.json 459e16e1, causal_engine.py 0643ceab, quote_read.py dab9b6f4, causal_quote_gate.py d60de2f8, budgeted_score.py a668d50f | `git show` at 7eef5b61 and 2c77fe86, hashed |
| Prompts files (section 3) | cladder c70468d4... (864), corr2cause c232ada9... (500), subset 725814... (269), manifest 7ef83871... | `_handoff\B_SIZES_CAUSAL.json` phase2, `_handoff\BCAUSAL_DONE.json` |
| Restriction script (section 3) | external/s05/CAUSAL_B1/causal_b1_stage.py 449dca7c92569247ff76fe207819331bff94afbee943d80f99273ce77d2430d2; proof test_causal_b1_stage.py d5ce398ad2766feb743363ba7c95e526cd05d304a5f74463a966c748ace30403 (13 of 13, neutralised fail and restored pass for each form) | written 3 Dec; DECISIONS D-1269 |
| Passes file (`--b1-passes`) | `[{"name": "causal", "replay": true, "args": ["--paths", "sdpa"]}]` plus LF, SHA-256 20975088bdb334303d3a67f77ccfa04383782cb71a76067f44d7d464fb5894c2 | the stager writes it; launch steps section 1 |
| Not-sure form version (section 5) | NOT_SURE_FORMS 2026-12-02.1 via ABSTAIN | budgeted_score.py, adapters' b1_labels |
| Rows adapter (section 5) | not a launch slot: built before role C scores | D-1247 point 6 |
| B1 replies file (D-1247 point 5) | the sorted digest list over each machine's results/ tree, by external/s05/CAUSAL_B1/causal_b1_replies_digest.py 477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38 (proof test_causal_b1_replies_digest.py 92993f9f7e6d3da31c91329dafa991d528e58e486648a5d522e1d434a92b7254, 10 of 10) | written 3 Dec; DECISIONS D-1269 |
| Start files (section 6) | start_causal_b1_launch.cmd, start_causal_shimmer_launch.cmd, role B's start_b_causal_b1_stage.cmd | D-1247 point 7 |
| Counts and caps (sections 6, 7) | 269 B1 calls; caps 4.95 USD for the B1 pass, 5.00 for the Shimmer pass | D-1262, D-1247 point 7, launch steps section 6 |

## Note of 3 December 2026 (two Opus checks, fixes B4 and B5): precondition and labels

Written before any causal reply or figure. (B4) D-1247 point 5's "replies file": the B1 replies digest is the sorted
concatenation of both machines' per-run lists (one line per file under each run's `results/` tree, as
`external/s05/CAUSAL_B1/causal_b1_replies_digest.py` writes it, D-1269), with one SHA-256 over it. The composition
step refuses any other digest. Precondition of the Shimmer pass: that refusal is built and proved, with a fixture
whose check is neutralised (a wrong digest passes) and then restored (the wrong digest is refused), and its file and
SHA-256 recorded in DECISIONS before the Shimmer pass is launched. (B5) The sets are named "CLadder v1 balanced, no split" and
"Corr2Cause v2 release development file (data_v2/data_2class/dev.csv, a9707b62...)" in every table and in the selection line.

## Note 2026-12-03 09:46 +0300 (D-1289): the Shimmer pass commit

The Shimmer pass (arm E, fields form, 269 questions; QS composed after it) is named here, as section 2 asks at its own launch: commit 35ecbe911bae93f576e1f5553f4d3343c1e661e1 (tag causal-shimmer-35ecbe91), version label "new Shimmer 35ecbe91". Its staging digests, passes SHA-256, component text and start file are written into DECISIONS at its launch, before any reply. The plan section 9 rows and the section 4 pins are unchanged at this commit (D-1289). Written before any causal Shimmer reply or figure.

## Note of 3 December 2026 (D-1292 result, D-1088 procedure): the Shimmer pass's item-limit stop and its one retry

Written before any causal Shimmer reply or figure was opened by anyone; the lead holds counts and hashes only.
The Shimmer pass launched at 10:09 (D-1292: 269 fields prompts in six staged items cs1_m1a to cs1_m2c, item limit
15 minutes) ended with both machines at remote_exit 0 and all six items stopped by the light path's item time
limit (exit 124 at 900.1 s, integrity not set); 181 of 269 reply records came back, about 30 s a call. Where this
note and sections 6 and 7, the D-1247 addendum point 7 or the D-1262 note differ, this note wins.

R1. Retry rule, every arm alike (rule 21). A staged item ended by the light path's item time limit, or never
    started because its machine or the run deadline stopped first, is run again once under this rule (items still
    unfinished after that retry fall under R6, rule 13, each later run under its own decision line), unchanged in prompts,
    commit, pin, install lock, passes file, decoding and machine type; only the cut into staged items and the
    time settings may differ. The rule holds for B1, E and any later local pass. B1's pass had no such item (six
    of six at exit 0, integrity passed), so B1 is not run again and its replies digest afdb0420 stands. No retry
    is given for a reply's content, form or length.

R2. Which reply counts. The retry runs all 269 fields prompts again, at 35ecbe91, staged again by role B with the
    pinned stager 449dca7c (fields form, 2 machines, 9 parts a machine, prefix cs2, 18 items of 15 or 14
    prompts; the same prompts in the same order on the same machine as cs1). For every prompt, E's reply is the
    retry's reply record, from an item that ended at exit 0 with integrity passed, and no other. The first
    launch's 181 records are used for no figure, no label and no fallback, and are not opened; that launch is
    reported on its own line by counts (269 asked, 181 records, six items at exit 124, minutes and USD), never
    compared with anything. A prompt with no retry record is F for E and counts wrong (rules 20 and 21); QS
    takes B1's label for it by section 4's rule. The composition rule, the quote check and section 5 are
    unchanged.

R3. Factor record. The Shimmer pass named in the D-1247 addendum point 5 is the retry: its factor record is the
    one compared with the B1 pass's, and the fixed note line beside every JOINT figure names the retry's start
    and end times and adds "an earlier launch of this pass was stopped by the item time limit and is not used".

R4. Machines, time and cost. 2 A10, 65 s apart, hold 100, run 120, item 20 minutes (an item of 15 calls takes
    about 9 minutes at 30 s a call and about 13 at 45 s). Guard forecast 2 x 2.795 = 5.59 USD, caps
    2 x 4.19 = 8.39 USD, expected about 4.2. The line "the Shimmer pass keeps its own cap 5.00" reads: first
    launch 4.95 (spent about 2.7), retry 8.39; the step stays under the 50 USD pre-approval (D-1127) and the 750
    USD limit, with at most 4 loop machines running (D-1232).

R5. Read time. The first launch's read time (12:09) is not moved; its line is the stop above, and its prompts are
    read on the retry's line (rule 13). The retry's read time is T0r + 195 minutes, T0r being its first machine's
    launch_intent time, written in DECISIONS with the forecast line before the launch and never moved. The read
    is taken earlier only if both machines have exited and all 18 items are at exit 0 with integrity passed.

R6. Late items (rule 13). An item not at exit 0 with integrity passed at the read is not dropped: role C scores
    at the read with its prompts as F ("incomplete: n of 269" beside the figure, no outcome word for that set),
    and the missing staged items are run again unchanged under R1's limits and read on their own later line,
    the earlier figure kept beside it.

R7. What does not change: the 269 ids, the draws, the prompt forms, the commit 35ecbe91 and its label, the
    component text, the passes file (20975088), the pin and lock, the A10, the B1 replies and their digest gate
    (D-1290), the scoring rules and outcome words, who scores (role C, once, after this pass).
