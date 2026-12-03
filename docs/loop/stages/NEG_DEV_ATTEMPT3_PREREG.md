# Negotiation development reading, attempt 3 (the same 36 v2dev_1 items, Shimmer, B1 and cloud reference, one prompt sentence added): pre-registration

Status: written 1 December 2026, 22:05 to 22:15 +0300, on the operator's orders G-20261201-2137 (attempt 3) and
G-20261201-2202 (all 36 read by 23:45), under G-1610b; before any attempt 3 reply exists and before any request,
seal, light run or cloud intent of attempt 3. Two blind Opus reviews follow; their fixes are listed in section A9.
Order of filling: every "[filled ...]" value (A2 item 2, A5 (c), A6) and A9 are filled first; only then is this file's
SHA-256 computed and recorded in DECISIONS.md under a decision id, before the unpaid fixture run and before any launch.
Any edit after that voids attempt 3.

Only counts and digests were used: role S's step 0 count (<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT3\STEP0.json,
schema nat3-step0-v1, counts only) and role S's attempt 2 hand-back digests (NAT2_HANDBACK.json: digests, no id or
text). No model reply, label, answer key, item text or card was read for this file.

Rules, in order of rank: docs/loop/RULES_20261201.md (the 1 Dec rules); the frozen file and the attempt 1 file as
attempt 2 names them; the attempt 2 file docs/loop/stages/NEG_DEV_ATTEMPT2_PREREG.md (FINAL, commit 30ccd861,
SHA-256 06b9f6150171a3c3ec63e891ac799f5ba3ceead2073c699fe8658c0b9a87e3d4), whose text is copied word for word in
Annex A below. Every rule of Annex A applies to attempt 3, with "attempt 2" read as "attempt 3", except where sections
A1 to A9 below change it. Where they differ, sections A1 to A9 win. Attempt 2 section 8 item 5 (no attempt 3 under
that file; an attempt 3 only on the operator's own order, with a new pre-registration before any attempt 3 reply) is
met: G-20261201-2137 is that order and this file is that pre-registration.

## A1. What makes this attempt 3: one declared change

Attempt 2 ended "no score" at the smoke (coverage only failed; engine, adapter and auditor checks passed). Step 0
counts (counts only): on the attempt 2 smoke, 4 items, 25 M10 rows, B1 had 16 rows not answered, all no_piece, and no
reply reached its allowance (largest 568 of 2,048 tokens); the system had 5 rows not answered, all withheld by the
auditor, no_piece 0 (largest 1,293 of 4,096). Attempt 1: B1 67 of 139 no_piece, none at the allowance; cloud 20
no_reply and 2 no_piece. Misses with no reply at the allowance mean the reply stopped early and left proposals out,
so the one change is a prompt change, not an allowance change:

- One sentence added at the end of the advice form's `instructions` in benchmark/baselines/neg_advisor_prompt.json:
  `Write an entry in "proposals" for every proposal id listed above, none left out, each with its "stance".`
- Commit 02269d723c25aa6bfee386dc0cf7e1257cefe332 on branch negatt3/prompt, parent e9cccd28 (tag
  v1.0-beta-freeze-2); it changes only that file (one line). New file SHA-256
  8f522d35548115f742e65897c3fd28fa467c041b8ad9bc78521f2ff9f01d69fa.
- It is a prompt change for every arm: b1 and system_advice share `advice.instructions`, and the cloud reference
  reads B1's texts byte for byte. Nothing else moves (FACTORS-A): code, scorer, reading tools, allowances (Shimmer
  4,096, B1 2,048, cloud 2,048), decoding, models, set and machine type are attempt 2's. Every figure of attempt 3 is
  read as "attempt 2's package plus this sentence".
- The bound commit of attempt 3 is 02269d72 for every place Annex A names e9cccd28 as the run's commit (the light
  path's --commit, the staged digests, the prompts build). The light path pin pin_bcv_e9cccd28.json and install.lock
  are reused unchanged; the unpaid fixture run of the stager (Annex A section 6 order) shows light_run.py accepts them
  with --commit 02269d72 before any paid launch; a refusal there stops attempt 3 before any spend.

## A2. Reuse of the 36 items, conditions

The same 36 items are reused, only under all of these conditions; any one failing stops attempt 3 before any launch:

1. Same item-id digest: abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff (attempt 2's 36-item digest,
   role S's NAT2_HANDBACK.json `items_sha256`). Role S's rebuild must print exactly this value.
2. A new prompts digest: every attempt 3 prompts file's `config_sha256` differs from attempt 2's
   (dd37232ffa620feb4e616c7b256fb51dbc9520ae4c7abfaf4cb5047ea4c23405) and equals the one the builder computes from
   02269d72's neg_advisor_prompt.json. The new prompts, smoke, chunk and cloud SHA-256, token sum and maximum
   (against 24,000), filled from role S's NAT3 hand-back (NAT3_HANDBACK.json SHA-256
   c1ebbe14eb63684edbd7de733a3e4cd37243601583a186614a01b86b43207816, round 2 of 1 Dec 23:14 to 23:16, exit 0, code head
   02269d72, 36-item digest equal): config_sha256 3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac
   (differs from dd37232f...); smoke af5fccc45eb514d96c8b35dd37244bdecbd6540124775b5e24ed857ab4bf7c4a (4 items, items
   3b616a01...); c1 191ce5bfcb237d5fd5bbfa072de88f818bb1f953536a808ee496ffe26e64b256; c2
   cbf38ee86bac4110d1c99de38606fa44c711869f47e932264e8d5013a360035b; c3
   aec6082e8f0c1ef1df2943675989584480cf838682161171d027efbdca99292a; c4
   58e122e611ae0cc877b81b5c84c51fcac205b0d121f6afe636d73dfd96054d99; c5
   6fc2c09844865c7d00ee8ebb2320cf11a94016b6c3075207e6fec839369bd88b; c6
   fcc26302c6ade1125f7ff55d541105f23e92393fbfff64236adce7b8e724f6e0; all 7d830f5f12d4297f27040b9976c822eb0b5ffc6ed0abb4b36cbaefecd0407259;
   cloud chunks b604cdc5c95d0fcb1acfdda015ce9f0b7eee0f0fbc4aff150a92af1189ca93d4 (32); cloud smoke
   8b6823d55474c1d4079759dbbca06841a4f4ae76d6da4e03c5f3ea47a601baed (4); tokens sum 92,637, maximum 5,669 of 24,000;
   builder d67459d6..., scorer b55e2cc7..., nat3_build.py 2fcf0b27....
3. Only counts of attempts 1 and 2 were seen: their coverage counts, drop reasons and allowance counts (step 0). No
   reply, label or score of either attempt was read. This is said in the limits (A8) beside every figure.
4. Attempt 2's replies are never scored or re-scored; attempt 1's neither (Annex A section 7).

## A3. Arms (Annex A section 5, with one conditional named second system)

| Arm | What it is | Role |
|---|---|---|
| Shimmer (plain) | Annex A's Shimmer arm at 02269d72, unchanged otherwise | headline |
| Shimmer with the SFT LoRA adapter ("Shimmer+LoRA") | the same groups at a commit of negatt3/prompt plus the adapter loader d4e030a0 and its switch commit 3f9b5c67 (config/adapter_lora.json `enabled` true, adapter a2-20261201/adapter_sft, adapter_model.safetensors SHA-256 1abb661ce98f0895c636735de03ae3069ba2cf98707ebd54d55c0c8f69a34ec3) | named second system under rule 11, conditional (below); plain Shimmer always reported beside it |
| B1 | Annex A's B1 arm, unchanged | comparison |
| Cloud reference | Annex A's cloud arm on the new B1 texts | descriptive only, never part of Shimmer (rule 1) |

Shimmer+LoRA: not run under this file. The advice form loads no group on the adapter's base model: scripts/adapter_lora.py
at d4e030a0 wraps a load only when the model id equals `base_model` (unsloth/phi-4-bnb-4bit, JUDGE's model); the
advice run's groups load the producer (b1, system_advice: unsloth/Qwen2.5-7B-Instruct-bnb-4bit) and VERIFIER's auditor
(system_audit: Phi-3.5-mini). On this form the switch would wrap nothing and the arm would equal plain Shimmer. It is
declared here as the rule 11 named second system and written "not run: the adapter's base model is not loaded by the
advice form" in every report of attempt 3. No switch, group or registry change is made under this file.

## A4. Smoke and chunks: one fixed rule, run in parallel (replaces Annex A section 6 "Order" and "At most 3")

- Order of the 36 ids: by the SHA-256 of the id (UTF-8), ascending, as attempt 2's builder ordered them.
- Smoke: positions 5 to 8 of that order. Attempt 2's smoke was positions 1 to 4, so this rule excludes attempt 2's
  four by construction.
- Chunks of the other 32 (positions 1 to 4 and 9 to 36, kept in that order): c1 5, c2 5, c3 5, c4 5, c5 6, c6 6.
- Machines: 7 (smoke plus 6 chunks), each gpu_1x_a10 (gpu_1x_a100_sxm4 only if A10 capacity is refused, one type
  per chunk, named in every report). Launched in waves of 3 (smoke, c1, c2; then c3, c4, c5; then c6), 60 s
  between launches, so at most 3 launches fall in any 3 minutes; up to 7 run at once. This replaces Annex A's "at
  most 3 rented machines at once", first on the operator's order G-20261201-2202 (all 36 by 23:45, which lapsed with
  the 22:08 stall) and now to meet rule 14's step targets; the HTTP 429 lesson is kept by the 60 s spacing. A launch the provider refuses is tried once more after 60 s; a chunk not started is
  counted not answered on the read-time line.
- The chunks run at the same time as the smoke, not after it. The pre-registered rule stays: chunk replies of an arm
  are read and scored only if the smoke is a go on that arm. On a no-go of an arm, its chunk replies are not read and
  not scored; they are kept unread for the record.
- The smoke's 4 items are not in any chunk, so they are part of the 36 read: on a go of an arm its smoke replies are
  scored with its chunk replies (4 plus 32 is 36). This replaces Annex A's "Smoke replies are never scored" for
  attempt 3; the go itself is read from coverage and provenance only, before any score.
- No peeking before the go: (i) the go or no-go of each arm is computed by script from the smoke's records only
  (coverage and provenance) and written in DECISIONS.md, with its time and the smoke coverage counts, before any chunk
  reply file is opened, copied to a scorer or scored; (ii) the rule 15 scorer takes no chunk reply of an arm before
  that line; until then chunk results are only stored and counted by digest; (iii) watching the chunks shows only
  machine state and the number of items finished, never coverage, drop reasons or token counts; (iv) chunk replies of
  an arm with a no-go are never read or scored, also not on the "after the read time" line and not in any later attempt.
- On a B1 or cloud no-go, every chunk machine and the cloud run are stopped at once.
- Unpaid first, as Annex A: the fixture run of the stager and scorer wrapper at 02269d72, then the paid launches.
- Cloud: a 4-call smoke on the smoke 4 and the 32-call run on the chunks' items, started together; the same
  go and no-go reading.

## A5. Smoke go and no-go (Annex A section 6, one check made exact)

- Go per arm as Annex A: (a) at most 5 percent of its rows not answered, counted only by attempt 2's smoke tool
  external/s05/NEG_ATT2_LIGHT/nat2_smoke_cov.py (SHA-256 04ac2f62b4a9e6c5286af05c0798ca2b33d191b2810eacf6a4f85d292008bff4,
  unchanged: the Shimmer arm read as the scorer's `system` arm, group system_advice through system_python and withhold
  with the development config's marking, by tools/coverage_check.py), the same reading that gave attempt 2's no-go;
  no other reading decides the go; (b) engine and version equal to attempt 1's
  bundle; (c) on system_advice rows, the full loaded digest string equals exactly the string
  benchmark/baselines/bare_model.checkpoint_record builds for the tuned producer from config/final_models.json at
  02269d72, that is `<revision>:<model.safetensors SHA-256>+adapter:8354d6545272399ea6771f1a6b560309e882fd7348f5c2be9cbd1bab01160703`
  (filled from config/final_models.json at 02269d72, producer spec: exactly
  `bdd404162d94997f390efbfa660eb3f21cbbc81d:99b85155b7bb40344d8c3938c8ec1147b27028804bca5d2e5559cb8e6533747d+adapter:8354d6545272399ea6771f1a6b560309e882fd7348f5c2be9cbd1bab01160703`),
  and on b1 rows it equals exactly
  `bdd404162d94997f390efbfa660eb3f21cbbc81d:99b85155b7bb40344d8c3938c8ec1147b27028804bca5d2e5559cb8e6533747d`; (d) on system_audit rows, the
  registry's auditor model. For Shimmer+LoRA, (c) and (d) as plain Shimmer plus the adapter identity of A3.
- Why (c) is made exact: step 0 found b1 and system_advice reporting the same digest bdd404162d94997f while the tuned
  load was true. Code read: benchmark/baselines/bare_model.py checkpoint_record builds the digest as
  `<revision>:<model.safetensors SHA-256>` for the base and the same plus `+adapter:<adapter SHA-256>` for the tuned
  producer; LocalBackend.prepare loads `tuned` through final_models.resident (base plus adapter) and `base` through
  load_base_checkpoint (no adapter); neg_advisor.run records that digest per group. The producer revision is
  bdd404162d94997f390efbfa660eb3f21cbbc81d, so a 16-character prefix is the revision and is the same for both groups
  by construction. The equal prefix therefore neither shows the adapter missing nor proves it applied. The full string
  shows the tuned checkpoint was selected; final_models.resident and verify_runtime apply and check the adapter.
- No-go, as attempt 2's narrowing: a Shimmer no-go ends only the Shimmer arm ("no score: smoke no-go" with its
  reason); a Shimmer+LoRA no-go ends only that arm; a B1 or cloud no-go ends attempt 3 as no score and every bar is
  inconclusive.
- The system arm's withheld rows: the auditor withholds unsupported advice by design (HONEST-OUTPUT-A); that is not
  changed. On attempt 2's smoke 5 of 25 rows (20 percent) were withheld, four times the 5 percent line, and the new
  sentence does not touch the audit. A Shimmer no-go on attempt 3's smoke is therefore likely, and it ends only the
  Shimmer arm. The D-950 figure (every empty or withheld answer counted wrong, withheld on their own line) is
  reported for the Shimmer arm in every case, also with no score, as information only, never for G, a bar or the
  alpha comparison (Annex A section 7).

## A6. Read time (replaces Annex A section 7 read time)

The 23:45 time of G-20261201-2202 was not met: the lead session stalled at 22:08, before any launch of attempt 3.
New rule: read time = T0 plus 70 minutes, where T0 is the planned time of the first paid launch (the smoke). 70 minutes
is the 43-minute worst-case chunk (A7) plus the three launch waves plus margin. T0 and the read time are written as
clock times in DECISIONS.md, together with this file's SHA-256, before the first launch, and are never moved or
extended, whatever the launches, the smoke or retries do. If the first launch slips more than 30 minutes past the
planned T0, nothing launches until a new T0 and read time are recorded the same way. Items not finished at the read
time count as not answered on the read-time line (full coverage on 36, so that line may be "no score"); they keep
running and are read later under the same rules on their own line, "after the read time" (rule 13). G, bar_S and every
verdict come only from the read-time line.

## A7. Runtime and money (replaces Annex A sections 6 forecast and 9 figures)

- Forecast, worst case (every reply at its allowance, about 25 tokens a second): a 6-item chunk about 8 min B1,
  17 min Shimmer, 3 min audit and about 15 min boot, install and return, about 43 minutes; the smoke about 35 minutes.
  Attempt 2's smoke replies were far below the allowances (568 and 1,293), so the real time is expected well under
  this. Over the rule 14 target (20 minutes); cause as Annex A (both arms one after the other on one A10), its issue
  kept.
- Rented: 7 A10 at about 45 minutes each at 1.29 USD an hour, about 0.97 USD each, about 6.8 USD in all; each launch
  under the step pre-approval; inside the 700 USD limit (rule 4).
- Cloud: --max-calls 4 (smoke) and 32 (chunks' items), cap 3.00 USD for the two together, as Annex A section 9.

## A8. Limits added (beside Annex A section 10)

- Counts of attempts 1 and 2 were seen before this file (coverage, drop reasons, allowance counts); no reply, label or
  score. The prompt change was chosen from those counts.
- The 36 items are reused for a third time; attempt 3 is the same set under a changed prompt, not new evidence on new
  items. The prompt sentence was not tried on any item before this file.
- Smoke positions 5 to 8 differ from attempt 2's; no figure is compared across attempts.
- Shimmer+LoRA is declared and not run (A3); plain Shimmer is the headline.
- The operator's 23:45 read time (G-20261201-2202) was not met; the session stalled at 22:08 before any launch (A6).

## A9. Changes after the blind reviews

Two blind Opus reviews (1 Dec 2026, about 23:05 to 23:08 +0300, run by the lead after the 22:59 restart; the reviews
started before the stall were lost with that session), both GO WITH FIXES. Applied before any request:

1. Order of filling and when the SHA-256 is taken (header).
2. Shimmer+LoRA written as declared and not run, with the code reason; its money line and A8 line removed (A3, A7, A8).
3. Peeking guard: go and no-go written by script from smoke records in DECISIONS.md before any chunk reply is opened;
   no chunk scoring before it; watching shows counts only; a no-go arm's chunk replies never read (A4).
4. On a B1 or cloud no-go every chunk machine and the cloud run stop at once (A4).
5. The 7-machine basis restated after the lapsed 23:45 order (A4).
6. Go line (a) tied to attempt 2's smoke tool and reading, by hash; (c) made an exact equality with the full string
   filled before launch; the "settles it" overstatement corrected (A5).
7. The "at most 20 of 25" sentence deleted (A5).
8. Read time rule: T0 plus 70 minutes, recorded before the first launch, never moved (A6).

Where the two reviews differed (A: read time T0 plus 60; B: T0 plus 70), the longer, safer value was taken.

---

## Annex A. Attempt 2 pre-registration, word for word

Copied byte for byte below the next line from docs/loop/stages/NEG_DEV_ATTEMPT2_PREREG.md at commit 30ccd861
(SHA-256 06b9f6150171a3c3ec63e891ac799f5ba3ceead2073c699fe8658c0b9a87e3d4).

# Negotiation development reading, attempt 2 (36 v2dev_1 items, Shimmer, B1 and cloud reference): pre-registration FINAL

Status: FINAL, written 1 December 2026 (operator's order 19:02), revised the same evening after two blind Opus reviews
(both GO WITH FIXES, section 12), before any attempt 2 reply exists and before any request, seal, light run or cloud
intent of attempt 2. Its SHA-256 is recorded in DECISIONS.md under a decision id before the first launch. Attempt 1's
replies exist; no figure was written from them, and only their coverage counts and drop reasons were seen (SCORE.json
2a2ac793, DECISIONS.md result line of 30 Nov 06:04). No model reply, label, answer key, item text or card of any set
was read for this file. Only counts, digests and figures already in DECISIONS.md were used. Nothing under
shimmer-roles or benchmark/keys was read.

Rules, in order of rank: docs/loop/RULES_20261201.md (SHA-256 6b51a76c38a7fa1b27a6b1bedf26bca38b5d1edffae5155f6fe4da1fb6573f4e,
"the 1 Dec rules"); the frozen file docs/loop/stages/NEG_SCALE_AND_BAR_DATED_20261129.md (SHA-256
7687b2e8c73b34ddce29677f2fb5e6da910de280a936cb23937dc90b648b631c); the attempt 1 file
docs/loop/stages/NEG_DEV22_B1_CLOUD_PREREG_20261129.md (FINAL, SHA-256 ecc9a49bf656fd96e45bbf3935cec187534c665b62fdfc610dfed369a76387e0);
decisions D-1120 (attempt 2 questions Q1 to Q7), D-1121 (the 36 positions), D-1125 (Shimmer arm read in attempt 2).
The draft docs/loop/stages/drafts/NEG_DEV_ATTEMPT2_PREREG_DRAFT_20261130.md is superseded by this file. Where this
file says "as attempt 1", the attempt 1 file's text applies word for word, with 22 read as 36 and the item-id digest
read as this file's. No rule of the frozen file is changed, except as D-1125 decides (Shimmer read on development
items for attempt 2), as attempt 1 named D-1105 and D-1108.

Values marked "[filled before the request]" are copied, values only, from the named record before the first launch,
as attempt 1 section 10 item 21 did; filling them changes no rule, measure, threshold, set or scorer text.

## 1. What makes this attempt 2

Two declared changes, both fixed before any attempt 2 reply:

1. A new set: the 22 assembled v2dev_1 items of attempt 1 plus the 14 GEN_API12 items (positions 35 to 48), 36 items
   with a new item-id digest (D-1120 Q1, D-1121). Generating the never-started positions 35 to 48 redraws no
   generated item, so it is not regeneration and the frozen file's fresh-draw rule does not apply (D-1120 Q1,
   D-1121); the shortfall is reported, never filled. This is the change that makes the reading attempt 2 and not an
   infrastructure retry of attempt 1.
2. A Shimmer arm, read on the same 36 items under this same file (D-1125; it replaces D-1120 section 6 "Shimmer not
   read" for attempt 2 only).

Not changed (FACTORS-A: no other factor moves): the negotiation code, prompt config, scorer and reading tools are byte
identical between attempt 1's bound commit fc3ff657 and this attempt's commit e9cccd28 (checked: `git diff fc3ff657
e9cccd28` is empty on benchmark/baselines/neg_advisor.py, benchmark/baselines/neg_advisor_prompt.json,
benchmark/baselines/replay_prompts.py, tools/score_neg_advisor.py, tools/neg_reading_check.py, tools/reread_replies.py,
tools/answer_form.py, tools/coverage_check.py, config/neg_advisor_dev.json). Run mechanism and hardware change (the
rented light path, section 6); under rule 9 of the 1 Dec rules that is not a system change and is named in every report.

Recorded factors: generator versions GEN_API7, GEN_API8, GEN_API9 (the 22) and GEN_API12 (the 14, claude-sonnet-4-6,
three parts P1 to P3, 1.9060 USD, DECISIONS.md result line of 1 Dec 01:41); run path (light path); machine type per chunk.

## 2. Items

- Set v2dev_1, 36 positions: 8, 9, 11, 12, 14, 15, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34
  (attempt 1 file section 1) and 35 to 48 (GEN_API12 P1 35 to 40, P2 41 to 46, P3 47 and 48; 14 of 14 finished and
  assembled, plain structure).
- Shortfall 12 of 48, reported beside every figure and never filled: positions 1 to 6 (GEN_API2), 7 and 10
  (provider-refused), 13, 19, 20, 29 (generated, not assembled). Not a random draw of v2dev_1.
- Item-id digest: SHA-256 of the 36 item ids sorted, one per line, each ended by LF, UTF-8 (attempt 1 form)
  [filled before the request, from role S's set record]. The prompts builder, health script, scorer wrapper and
  stager refuse another digest.
- No item is added or removed after any attempt 2 reply exists. An item that cannot be built is reported as further shortfall.
- v2val_1 stays closed: no arm of this file runs on a v2val_1 item (D-1108).

## 3. Free counts before any arm (as attempt 1 section 2, recounted on the 36)

Role S recomputes, with no model output and before any arm: the constant floors, the declared-rule ceilings of M10 and
M4 (open stance off), the undecidable share, the spread test, D1 to D4, H1b, the narrow test, and the label-dependent
floors and health of M1, M5, M2, RL with the carried pilot label ceilings (attempt 1 tables 2.2 and 2.3; the 14 new
items are not labelled, as the 22 were not, D-1106). Attempt 1's health values are not carried: they are recounted on
the 36 (D-1120). Scripts: rule_ceiling.py and ndev22_health.py at their attempt 1 SHA-256, given the 36-item digest
[filled before the request: the hand-back names and SHA-256]. An unhealthy measure gets no G and no bar and is
reported indicator only, raw.

Attempt 1 count (role S, free, counts only, from attempt 1's SCORE.json 2a2ac793 and its saved run records, no reply
content): per arm (B1, cloud) the stance miss reasons no_reply, no_piece, no_stance, stance_not_declared, and the
number of replies that reached the allowance. Recorded under the decision id before the request [filled before the
request]. It is information for the record and changes no rule, measure, setting or allowance of this file.

## 4. The three tasks and their measures (rule 2 of the 1 Dec rules)

Each task is tied to exactly one existing measure of tools/score_neg_advisor.py (`item_parts`, `FIGURES`, unchanged;
definitions as frozen file section 1). No new scorer.

| Task (rule 2) | Measure | What it scores | Role in this file |
|---|---|---|---|
| T1 our side's position | M1 | conflict per proposal against our side's declared positions, macro F1 over the key's classes | bar measure (frozen 5.7), task figure |
| T2 whether earlier red lines held | RL | on proposals resting on a declared red line with a held or not held outcome, the arm's holding stance agrees with held (`red_line_part`, agree / on_declared) | declared not assessable on its key (attempt 1 section 2.2): raw figure with its interval only, no scale, no G, no bar, whatever its health row shows |
| T3 how to use the other side's current position | M4 | the advised stance matches the proposal's fate in the next round (accept with kept, counter with changed, reject with removed; `open_stance_m4` false) | bar measure (frozen 5.7), task figure |

Why these: M1 is the only measure that scores the advised party's own position against each proposal; RL is the only
measure of red lines held; M4 is the only measure that scores the advised move against what the other side did with
its proposal. M10 (open point) is read off the same stance as M4 and so is not taken as a second T3 measure; it keeps
its attempt 1 role as a bar measure (G and bar_S, section 8), with its own alpha line.

Also reported beside, as attempt 1 and never as a task figure: M2, M5 (indicator), M1m, M7p, M7r, M8 on their
fixed lines (frozen 5.7), per-class rows (frozen 5.8). RL's red lines in these cards are the persona's firm positions
from the card; under D-993 such firm wording on a single round is "claimed, unconfirmed", so the RL figure is labelled
"firm wording held (card), not an entered or inferred red line" beside it.

## 5. Arms

| Arm | What it is | Role |
|---|---|---|
| Shimmer | group `system_advice` of the advice form as the commit's neg_advisor_prompt.json declares it (local_producer, PROCESSOR, tuned checkpoint, schema constraint), with the derived `system_audit` pass (local_auditor, VERIFIER, base checkpoint, decide by choice); no stance-context arm, no optional switch; primary reading kept and marked (`audit_unsupported_kept` true in config/neg_advisor_dev.json at e9cccd28), the withheld reading beside | headline |
| B1 | group `b1`, the bare base checkpoint of the same producer, one call an item, as attempt 1 (B1-ARM-A) | comparison |
| Cloud reference | `cloud_reference_b1.py run-negotiation` on B1's prompts byte for byte (the `texts` form), model id and deprecation read live from the provider and written into the run's record | descriptive comparison only, never part of Shimmer (rule 1) |

- Shimmer runs on the open model only; no cloud call and no mixture is part of the Shimmer arm (rule 1).
- Plain Shimmer only. The NEWPOOLS section 4 fallback to the bare model is not used here, so no named second system
  is scored (rule 11). This departs from D-1123's "Shimmer (with fallback)" wording on the safe side: one system,
  read as it is.
- B1's model, stated: the b1 group's base checkpoint of the producer (the model the attempt 1 token counts were made
  for), exactly as attempt 1. Note for the record: the 19:02 brief said "bare Phi-4"; the records of attempt 1 and the
  commit's prompt config name the base producer checkpoint for group b1. On that doubt the arm is kept as attempt 1
  (no change), and Phi-4 is not used for B1 here.
- One prompts file for B1 and Shimmer: role S builds it with the commit's `neg_advisor.py build --set <36-item set>
  --form advice --groups b1,system_advice`; the cloud file is role S's `--groups b1` build of the same set (byte copy
  rule of attempt 1 section 3 for the b1 texts). Prompts, smoke and cloud file SHA-256, token sum and maximum against
  24,000 [filled before the request, from role S's hand-back].
- Output allowance, each arm's own, as the commit declares it (`neg_advisor.advice_allowance`): Shimmer
  (system_advice, plain method) 4,096 new tokens (D-725; benchmark/baselines/neg_advisor_prompt.json line 11 at
  e9cccd28); B1 2,048; the cloud reference 2,048 (--max-tokens as attempt 1). Nothing is changed from the commit:
  candidate C3 (raising any cap) is not taken (D-1120 Q3; on doubt, no change). The count of replies that hit their
  own arm's allowance is reported per arm beside the figures.
- Candidates C1, C4, C5 are out (D-1120 Q3). C2 is in: EMPTY-TAG-A tagging and the empty listing by item id.

## 6. Run path and hardware

- Shimmer and B1 run through the rented light path (rule 18), tools/loop/light_run.py as pinned in NEWPOOLS section 21:
  light_run.py SHA-256 8e47665ca64f23f2abf96d29e56f4a5da69993a40fc9be739d77d9e7d27ffbaf, light_remote.py
  749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 (both checked equal on 1 Dec before this file), pin
  external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json SHA-256 56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3,
  install.lock 2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38, commit e9cccd287d64a628b7b1bc546bc901fdcb00941c
  (tag v1.0-beta-freeze-2). The pin holds every model the advice form needs (the producer base, the auditor, Phi-4,
  bge-m3) and the tuned producer adapter comes through the commit's frozen files; the negotiation forms ride the
  replay pass (`replay_prompts.is_neg_advisor`), which is the light path's B1 slot. Both groups of one item therefore
  run in one replay pass on one machine. The light path's provenance labels that slot "B1"; the arm of every reply is
  its prompt's group (b1 or system_advice), read by `neg_advisor.py answers`. Declared here so the label is not misread.
  What is still missing before the first run is listed in docs/loop/stages/drafts/NEG_ATT2_LIGHT_PATH_NOTE.md; each
  missing piece is built and named with its SHA-256 under the decision id before the first launch.
- Hardware (rule 9): the same package (code, weights, engine, decoding settings, prompts) on other hardware counts.
  Machine type per arm: Shimmer and B1, gpu_1x_a10 (the pin's candidate); gpu_1x_a100_sxm4 only if A10 capacity is
  refused, as NEWPOOLS section 21. The two groups of an item always run on the same machine, so every paired
  Shimmer-minus-B1 figure is within one machine type. Every report names the machine type of each chunk. Cloud
  reference: the provider's API, its live model id named. No engine switch.
- At most 3 rented machines at once (NEWPOOLS section 22, after HTTP 429).
- Order (D-1120 Q7): an unpaid fixture run of the stager and scorer wrapper; then a 4-item smoke, one machine, both
  groups, and a 4-call cloud smoke; then the 36-item part over at most 3 machines (12 items each) and the 36-call
  cloud run. Smoke replies are never scored.
- Smoke go, all of these per arm: (a) at most 5 percent of its rows not answered (coverage only, never a score);
  (b) the provenance records an inference engine and version equal to attempt 1's NEG_DEV22_B1 bundle; (c) on
  system_advice rows, the tuned adapter SHA-256 equal to the one config/final_models.json at e9cccd28 names; (d) on
  system_audit rows, the auditor model the commit's registry names. Any difference is a no-go.
- Smoke no-go, a declared narrowing of D-1120 Q7 for the added Shimmer arm: a Shimmer no-go ends only the Shimmer arm
  (written "no score: smoke no-go" with its reason); a B1 or cloud no-go ends attempt 2 as no score, per D-1120 Q7,
  and every bar is inconclusive.
- Runtime forecast (worst case, every reply at its own allowance, about 25 tokens a second as attempt 1's launch
  folder assumes): B1 about 82 s an item, Shimmer about 164 s an item plus its short audit choices; a 12-item chunk
  about 16 min B1, 33 min Shimmer, 5 min audit and about 15 min boot, install and return, so about 70 minutes a
  machine; the smoke about 35 minutes. This is over the rule 14 target (bare and Shimmer arms 20 minutes). Cause: one
  A10 runs both arms of its items one after the other, Shimmer's allowance is 4,096 tokens, and the provider limit
  holds the part to 3 machines at once (HTTP 429, NEWPOOLS section 22). It goes to the status table with this cause
  and gets an issue to shorten it, as rule 14 requires; the forecast changes no rule here.

## 7. Scoring (as attempt 1 section 5, with Shimmer as the scorer's own `system` arm)

Order, each step before the next: (1) NEG-READING-A known sample first, failure stops with no score; (2) D-871 coverage
per arm, `tools/coverage_check.py` unchanged, full coverage on all 36 declared items: above 5 percent not answered,
that arm gets no score; (3) `neg_reading_check.checked_report` with the oddity alarm (more than half not answered for a
reading reason: "okuma hatasi olabilir", no score), its per-item rows equal to `item_parts`; (4) figures by
`item_parts` and `FIGURES` on all rows per arm, 95 percent BCa cluster bootstrap, items as clusters, 2000 resamples,
seed 20261113; (5) D-872 chance test beside every label figure (10,000 shuffles, seed 20261121); (6) G = cloud minus
B1, paired BCa, as attempt 1 step 7; (7) Shimmer minus B1 and Shimmer minus cloud, paired BCa on the same items, same
seed, information on development items.

- The scorer wrapper is attempt 1's ndev22_score.py (SHA-256 299469d69157ddafc80b206a93991af77be6d544e89d9c3401cdd1a35b69ffa3)
  extended only to pass the Shimmer answers as the scorer's `system` arm and to take the 36-item digest; the measures
  and figure functions stay the scorer's. Its new SHA-256 and its fixture proof (the attempt 1 cases plus a Shimmer
  arm with and without a score) are named under the decision id before the request [filled before the request].
- Scored by script as each item finishes into one accumulating file; the table at the read time comes from it in one
  command; interim figures stay closed until the read time (rule 15).
- n of N everywhere: every figure carries its answered rows of rows and its items of 36.
- Second figure (D-950): beside every main figure, the figure that counts every empty or withheld answer as wrong; the
  empty item ids live in a listing in role S's report folder, the report gives the count and where the listing is;
  withheld answers are counted on their own line. An arm with no score under D-871 still gets this empties-as-wrong
  figure (n of N), as information only; it is never used for G, a bar or the alpha comparison.
- Read time, fixed now as a rule before the smoke launch: 21:30 +0300 on 1 December 2026, or 45 minutes after the
  last part launch, whichever is later, and never after 23:30 +0300 on 1 December 2026. Items not finished at the read
  time are not dropped: on the read-time line they count as not answered (full coverage on 36, so that line may be "no
  score"); they keep running and are read later under the same rules on their own line, "after the read time"
  (rule 13).
- G, bar_S and every verdict of section 8 come only from the read-time line. The later line is information only.
- No change after reading: nothing in this file, the set, the prompts or the scorer changes once any attempt 2 reply
  exists. Attempt 1's replies are never re-scored (D-1120 Q2).

## 8. Verdicts

1. Development bar (frozen section 5, as attempt 1 section 6): G and bar_S for M1, M10 and M4, as in attempt 1, each
   only when healthy on the 36 and when B1 and the cloud both have a score, read from the read-time line only.
   G interval including zero or G not above zero: "inconclusive", no bar. Either of B1 or the cloud with no score:
   every bar "inconclusive", no bar written. RL: raw only, never a bar.
2. Shimmer on development items: raw figure with interval, scaled where healthy, the D-842 form read as a development
   indicator only (at least 0.10 above B1; at most 0.10 below the cloud), and against bar_S where one is written. The
   claim reading stays the validation reading (frozen 5.5, D-1105); no claim is made from these 36 items.
3. Alpha line (rule 12 and rule 19): beside every Shimmer figure, the highest alpha figure on record on the same
   measure with its interval (table below). A Shimmer point estimate below its alpha line is "not enough" (rule 19),
   whatever the intervals. When the two intervals overlap, "not distinguishable from alpha at this sample size" is
   added beside that verdict, never in its place; neither wording becomes "better" or "worse". The alpha items are
   different items of a different kind (the 24 seen pilot items, the 31 untouched items and the cloud's 20-item
   subset; alpha origin "unsettled", frozen section 7), so every comparison with alpha is across sets and is said to be.
4. An arm with no score writes only "no score: <reason>" and its coverage count; no paired figure against it.
5. Stop rule (D-1120 Q6): if attempt 2 gives no score or no bar, there is no attempt 3 under this file; the measures
   stay indicator only. The lead does not ask (rule 3); an attempt 3 starts only on the operator's own order, with a
   new pre-registration written before any attempt 3 reply.

Alpha lines (from DECISIONS.md only; Shimmer's alpha "system" arm; rule 19: the highest alpha figure on record):

The lines used come from D-891 (DECISIONS.md line 8796): the adopted setting (round 2 with the fix) on the 24 seen
pilot items. Those items were seen when that setting was chosen, so the figures are likely optimistic and the line
is strict. The untouched-item figures are listed as also on record.

| Measure (task) | Alpha line used (highest) | Interval | Source | Also on record |
|---|---|---|---|---|
| M1 (T1) | 0.987 | 0.964 to 0.998 | D-891, line 8796 (24 seen pilot items) | 0.955 (0.924 to 0.980), 31 untouched items, D-928 line 9042, reproduced by role N's NREAD line 9200 |
| RL (T2) | none | none | D-993, line 9559: the alpha's red-line figures relabelled "firm wording found (claimed, unconfirmed; not a red line)"; no RL figure recorded | |
| M4 (T3) | 0.429 | 0.344 to 0.533 | D-891, line 8796 | 0.330 (0.244 to 0.435), the cloud's 20-item subset, D-932 line 9070; 0.299 (0.219 to 0.389), 31 untouched items, D-928 line 9044 |
| M10 (bar measure, not a task figure) | 0.473 | 0.403 to 0.561 | D-891, line 8796 | 0.407 (0.348 to 0.480), D-932 line 9070; 0.393 (0.342 to 0.452), D-928 line 9043 |
| M2, M5 (indicator) | 0.767, 0.897 | not recorded | D-928, line 9045 | |

Alpha cloud reference on the same alpha items (descriptive): M10 0.381 (0.334 to 0.449), M4 0.295 (0.221 to 0.364),
20 items (D-931, line 9062). Alpha B1: refused by the oddity alarm, no figure.

Report table (filled after scoring, in the companion record, never in this file):

| Measure | Task | Shimmer raw [BCa] (n of N) | Alpha line [interval] | B1 raw [BCa] | Cloud raw [BCa] | Shimmer minus B1 [paired] | G [paired] | bar_S | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| M1 | T1 | after scoring | 0.987 [0.964, 0.998] | | | | | | |
| RL | T2 | after scoring, raw only | none | | | | not assessable | none | |
| M4 | T3 | after scoring | 0.429 [0.344, 0.533] | | | | | | |
| M10 | (bar measure) | after scoring | 0.473 [0.403, 0.561] | | | | | | |

## 9. Money

- Rented: smoke one A10 about 35 minutes (about 0.75 USD), part three A10 about 70 minutes each, worst case (about
  1.51 USD each; section 6 forecast with Shimmer's 4,096 allowance; recomputed by tools/loop/step_cost.py at 1.29 USD
  an hour), each step under the 5 USD step pre-approval (D-708), inside the 700 USD
  hard limit (rule 4, D-1127). Every launch is a loop launch under the budget guard.
- Cloud reference: --max-calls 36 and 4 for the smoke; cap 3.00 USD for the two together. Forecast at attempt 1's
  prices (input 5.0, output 25.0 USD per million tokens): input about 36 / 22 x 57,940 x 1.25 = about 118,500 tokens,
  about 0.59 USD; output at most 40 x 2,048 = 81,920 tokens, about 2.05 USD; worst case about 2.64 USD, under the cap.
  Approved under rule 4 of the 1 Dec rules (API spend within the 700 USD limit is approved; no ask, rule 3), which
  replaces D-1120 Q4's "a new operator yes" for this run; the D-1113 balance check stays (credit on the account at or
  above the cap, no top-up or provider setting changed by the lead). A run the cap stops is reported with its
  answered count and goes through coverage; it is not topped up.

## 10. Limits, said beside every figure

- Made-up items (sampler v2 cards, Claude API generator), development only, never a final test; n = 36 with a
  shortfall of 12, not a random draw; intervals are wide and "inconclusive" is likely and final.
- Claude family across the generator, the labellers and the cloud reference: the cloud may gain from it.
- Alpha lines are on different items (24 seen, 31 untouched, 20) of a different kind and origin unsettled; the lines
  used are from the 24 items seen when the alpha setting was chosen, so they are strict; the comparison is across sets.
- M4 (the advised stance against the proposal's next-round fate) stands in for "use of the other side's current
  position"; it scores the advised move, not the reading of the other side's position itself.
- Breach on record: on 30 Nov 16:21 the lead read v2val_1 labeller figures before the development bar was written
  (DECISIONS.md breach entry near line 10892, against D-1108 and D-1109(2)); no v2val_1 key or system result was read,
  and nothing in this file uses those figures.
- RL rests on card firm wording, not on entered or inferred red lines (D-992, D-993).
- The label ceilings are the pilot's 24 items, carried (frozen 2.2); the 36 items are not labelled.
- Run mechanism and hardware differ from attempt 1 (light path, machine type named); attempt 1 gave no score, so no
  figure is compared across attempts.

## 11. Open questions of the draft, settled (safe option on any doubt)

| Draft Q | Settled | How |
|---|---|---|
| Q1 reuse the 22 | the 22 plus the 14 never-started positions, 36, new digest | D-1120 Q1 as corrected by D-1121 |
| Q2 re-score attempt 1 replies | never; counts from its SCORE.json only | D-1120 Q2 |
| Q3 which changes | C2 in; C1, C4, C5 out; C3 not taken: each arm keeps the commit's own allowance (Shimmer 4,096, B1 and cloud 2,048) | D-1120 Q3, D-725 |
| Q4 cloud money | cap 3.00 USD under rule 4 (1 Dec), no ask | 1 Dec rules 3 and 4 replace D-1120 Q4 |
| Q5 oddity alarm | separate; above 5 percent not answered is no score; full coverage on 36 | D-1120 Q5 |
| Q6 attempt 3 | none under this file | D-1120 Q6 |
| Q7 smoke | fixture run, then 4-item smoke; go needs coverage and equal engine, adapter and auditor provenance; a Shimmer no-go ends only Shimmer, a B1 or cloud no-go ends attempt 2 | D-1120 Q7, narrowed for the added arm |
| Shimmer read | yes, headline, plain Shimmer only, no fallback | D-1125; safe side of D-1123 |
| Second figure | D-950 empties-as-wrong beside every main figure, also for an arm with no score (information only) | D-950 |
| Unfinished at read time | counted not answered on the read-time line, read later on their own line; verdicts from the read-time line only | rule 13 |
| Read time | 21:30 +0300 1 Dec, or 45 minutes after the last part launch if later, never after 23:30 | this file |
| Alpha line | highest alpha figure on record per measure with its interval (D-891, seen items, strict) | rule 19 |
| B1 model | group b1 as attempt 1 (base producer checkpoint), not Phi-4 | no change on doubt |

## 12. Changes after two blind Opus reviews (1 December 2026, both GO WITH FIXES)

1. Allowance per arm: Shimmer 4,096 (D-725), B1 and cloud 2,048; replies at each arm's own allowance counted per arm;
   runtime forecast recomputed (section 6, section 9).
2. "Fresh draw" replaced: positions 35 to 48 redraw no generated item, so they are not regeneration (section 1).
3. "Before any attempt 2 reply"; attempt 1's replies exist, only their coverage counts and drop reasons seen (header).
4. Frozen file exception named: D-1125 (header).
5. Empties-as-wrong figure also for an arm with no score, information only (section 7).
6. Verdicts from the read-time line only; read time fixed (section 7).
7. Below the alpha line is "not enough" whatever the intervals; overlap wording added beside (section 8).
8. G and bar_S on M1, M10, M4; M10 row added (sections 4 and 8).
9. Alpha lines from D-891 (seen items, strict); untouched figures also on record (section 8).
10. Plain Shimmer only, no fallback; departs from D-1123's wording on the safe side (section 5).
11. Attempt 1 miss-reason and allowance count from SCORE.json, counts only (section 3).
12. Smoke go adds engine and version, tuned adapter SHA-256 and auditor model checks (section 6).
13. Smoke no-go narrowed for the added Shimmer arm (section 6).
14. Limits: the 30 Nov 16:21 breach line and the M4 stand-in line (section 10).
15. The per-machine forecast named as over the rule 14 target, with its cause (section 6).
