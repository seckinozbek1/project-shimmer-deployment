# Negotiation reading, attempt 4 (items not used before, four arms: B1, Shimmer (quote-checked), Shimmer (quote-checked) plus retrieval, cloud reference; a Python-filled proposal-id checklist and a shared "not sure" answer): pre-registration FINAL

Status: FINAL, 2 December 2026 18:11 +0300 (D-1210, D-1212, role S's build hand-back NAT4_HANDBACK.json dc370ad0 of
17:54; see the dated FINAL line below). Returned to DRAFT on 2 December 2026 17:16 +0300 under D-1207 (it was marked FINAL at 17:02 +0300 in
e5ce2afa, file SHA-256 a48d2abb38fcd4de8474c68c52a051d0bd95254ac95079b27db64dd26feefb92, but that SHA-256 was never
recorded in DECISIONS.md, so nothing launched and nothing is voided), first written 2 December 2026 from 11:55 +0300 under D-1147 (Fable's plan
docs/loop/stages/drafts/NEG_ATTEMPT4_PLAN_20261202.md, adopted with two changes: scoring by
benchmark/baselines/budgeted_score.py under rules 20 and 21, and launch only after the light_run late-finish fix
027ec081), revised 2 December 2026 from 12:15 +0300 under D-1150 (the quote-checked system is Shimmer's default),
D-1151 (a retrieval arm; items not used before; the no-harm framing) and D-1152 (Phase A of the quote-checked
default; attempt 4 carries a negotiation quote-check form), with role S's form counts (DECISIONS Result 12:07,
FORMCOUNTS.json SHA-256 0087cfbe8ecd564957cc3fa4eee63b2f6a58e83240a625f23e5f55b25fce1b0c), and filled 2 December 2026
from about 13:00 +0300 with the set decision (D-1155: S1-V), the development bar and the Shimmer arm against it (D-1157,
D-1158), the 750 USD limit (D-1164, replacing 730 of D-1160) and the build's digests (commit 42877560, branch negatt4/form; B12), and
revised from about 13:30 +0300 with the fixes of the two blind reviews (D-1174 and the lead's decisions; B13; review
fixes 87541262 on negatt4/form), and from about 15:30 +0300 with the fixes of blind review 3 (8 blocking, 14 not
blocking; it replaces the review texts that were lost; D-1196 and the lead's decisions; B13). Bound commit 87541262
(B12). The FINAL mark of 17:02 +0300 was withdrawn under D-1207; the file became FINAL again at 18:11 once the TO_FILL values
below were written and the open launch preconditions existed (role S's build request, the cloud runner, the smoke go spec,
P3 to P15 of docs/loop/stages/drafts/NEG_ATT4_LAUNCH_STEPS_20261202.md). Written before any attempt 4 reply and before
any attempt 4 build, request, seal, light run or cloud intent. Nothing in code or prompts is changed by this file.
Three blind Opus reviews were made (rule 3); their fixes are in section B13.
Returned to DRAFT, 2 December 2026 17:16 +0300 (D-1207, the lead's decision of 17:09 on the three blockers of the
launch steps file, 2ca6648f): (1) the light_run hold, run window and item minutes are recomputed from attempt 3's
measured staged-item times under light_run's rule run + 2N + 5 <= hold, with the money checked at worst-case caps
under 750 (B9, B10); (2) light_run.py and light_remote.py run from the lead tip, re-pinned to their lead-tip blob
SHA-256, the items still from bound commit 87541262 (B9 run path, as D-1206 for ContraDoc); (3) the B1 component
reason "attempt 4 B1 arm, bare model (D-1196)" (B9). The gate line stays "(gate failed)" with no wait (B12).
Timing filled, 2 December 2026 17:23 +0300 (D-1210, the lead's decision of 17:21 on D-1207's money finding): hold 114,
run window 78, item limit 56 on every light_run machine, the hold sized by the guard deadline over the longest follow
(B9), worst case 52.57 USD at caps (B10); role S's build and scoring on the laptop, tokenizer and Python only (B9,
P15). Still DRAFT then: P3 to P14 of the launch steps file remained (D-1210).
FINAL, 2 December 2026 18:11 +0300 (D-1210, D-1212, role S's build hand-back of 17:54): the cloud runner's route
`lead` at 849e4cc2 (D-1212, B9); role S's build NEGATT4_BUILD at 87541262 ended exit 0 (S_NEGATT4_BUILD.json
a7fb0a70: both working copies clean, heads equal, the three inputs and the QSR config at their pins, bundle verified),
NAT4_DONE.json 4c2a70c7 naming NAT4_HANDBACK.json dc370ad05fe384cbc932dc49a3b1f73472017dc153293c8877ef5868c78652ca;
40 items 7a78c82d (B8's digest), smoke 4 items 7a3a20ca; the 22 prompts files and the 2 cloud files each hashed on the
laptop equal to the hand-back; config_sha256 QS f67a2af8 and QSR bb48f25c, each equal to the builder's own digest of
neg_advisor_prompt.json and neg_advisor_prompt_qsr.json at 87541262 and not attempt 3's 3a0bef3b; panel overlap 0
(B3 item 4, P4); token maxima b1 4,489, QS 4,489, QSR 5,211, each under 24,000, so the largest prompt plus 6,144 is
11,355 of the producer's 32,768 positions (B3 item 6, P5); items whose every retrieval proposal is empty: 3 (h04,
h07, h09; 287 proposals, 60 empty, 272 passages, none cut or refused). The stager nat4_stage.py cbc0d2c9 ran on the
real hand-back at 18:10, exit 0: 22 staged items, 132 prompts (QS 8, QSR 4 a chunk), light_run's own reading equal,
staged_digests.json f3ba0cad4bf6850861c8ae0069977673c1ad5b06c47ff7ca9443e86aa153eecc, passes_nval40.json 72e7077a,
light_run list 2ff8adb7 (P6, P7; staged_digests records this file's pre-FINAL digest b05d332c, metadata only). The
build's prompts files carry no model fields (its provenance lines read "{}"), so the provenance strings of this
section B4 are confirmed by the smoke go's check (a) from the run's replay_measurement.json (B6), not at the build.
These build values are recorded in DECISIONS.md with this file's SHA-256 (B3 item 5).
Order of filling: the item-set decision (B3, S1) first, then every TO_FILL value of this file and B13; only then is
this file's SHA-256 computed and recorded in DECISIONS.md under a decision id, before the unpaid fixture run and before
any launch. Any edit after that voids attempt 4. The file is FINAL only when no TO_FILL is left. Launch-time values
(T0, the read time, the guard figures at each launch, the spend at launch, the API total, role S's build values, the
smoke go file's SHA-256, the fetch snapshot digest) are recorded in DECISIONS.md at launch, not in this file.

The beta's final negotiation measurement (Seckin 12:17, G-20261202-1218: "Yok zaten betadaki son ölçümümüz di mi o
zaman olsun"; D-1155, D-1171 item 8): attempt 4 on the 40-item validation set v2val_1 is the beta's final
negotiation measurement, and every attempt 4 results table heading says so (B7 item 8).

Framing (G-20261202-1201, D-1151), carried into every report and table heading of attempt 4: negotiation is Shimmer's
own task and the main success measure; the public benchmarks (ContraDoc, SciTab, SEM-TAB-FACTS) are a no-harm check,
where Shimmer keeps the bare model's ability, roughly equal. Honesty line (D-1150), beside every quote-checked figure:
the quote-checked system was made the default "selected on these test sets" (the public benchmark test sets, after
their results were seen); attempt 4 is its first use on negotiation, with a form written for it here, so its
attempt 4 figures are the first evidence on items not used before, not a confirmation of a measured negotiation gain.

Only counts and digests were used: attempts 1 to 3 coverage and drop counts (STEP0.json, S_NEGATT3_SMOKE_COV_R2.json,
DECISIONS.md D-1141), the attempt 3 light-run status files (stage seconds and file times only), role S's form counts
(B1) and the measured cost lines of GEN_API11 and the v2val_1 labelling (DECISIONS 30 Nov 08:10 and 10:48). No model
reply, label, answer key, item text, card or score of any attempt was read for this file.

Rules, in order of rank: docs/loop/RULES_20261201.md (the 1 Dec rules, with rules 20 and 21 of 2 Dec and the rule 21
addendum of D-1149); the attempt 3 file docs/loop/stages/NEG_DEV_ATTEMPT3_PREREG.md (FINAL, commit 2e54bb74, SHA-256
432b42aa68efec985a12bc153cc3ac041e32b28ffd84de8d0251c3a5b673ed7d), which carries attempt 2's file word for word as its
Annex A. Every rule of that file applies to attempt 4, with "attempt 3" read as "attempt 4", except where sections B1 to
B13 below change it. Where they differ, B1 to B13 win; where either differs from rules 20 or 21, the rules win.

Precondition (Annex A section 8 item 5: an attempt 4 only on the operator's own order, with a new pre-registration
before any attempt 4 reply): the orders are G-20261202-1131 point 3 ("fix the bare model's blank answers next", D-1143
item 4, D-1147) and Seckin's own words of 12:00 through G-20261202-1201 (D-1151: the retrieval arm, items not used
before). The item-set choice S1 (B3) is his, because each option spends money or a reserved set (B10).

## B1. Why attempt 4: the cause, from counts only

Attempts 1 to 3 ended on B1's no_piece rows: attempt 1 B1 67 of 139 M10 rows; attempt 2 smoke 16 of 25; attempt 3
smoke, with the one added sentence, 2 of 20 (D-1141, smoke no-go); Shimmer 0 in attempts 2 and 3. Shimmer decodes
under the tuple `advice_schema` (one entry per proposal id, in order) and cannot omit an entry; B1 and the cloud write a
free list and can stop early (benchmark/baselines/neg_advisor.py at 02269d72, lines 2138 to 2141).

Role S's unpaid form count (nat4_formcounts.py SHA-256 abd921aa1ed8be9902009955e703de3534b954fef40b94aec42f981460d4da91,
S_NEGATT4_FORMCOUNTS.json: head equals bound, clone clean, 14 digests equal, no part left out; FORMCOUNTS.json
0087cfbe...) reads:
- B1: C1 omission in every part with missing ids. Attempt 1: 67 of 139 ids missing (tail 32, inside 35) in 19 of 22
  replies, none at the 2,048 allowance. Attempt 3 c3 to c6: 36 of 138 missing, of which 10 are proposals.id drops (C2
  or C3), and 1 reply at the allowance (c5).
- system_advice: no missing entry in any part; its only losses are 3 replies at the 4,096 allowance with no readable
  object (c4 1, c5 2): C5.
- Cloud: 5 replies with no readable object, 2 missing ids.

Branch rule of the first draft, now decided by the count: C1 holds for B1, so the checklist (B2 change 1) is made. The
C2/C3 drops (10) are left to the reading as they are (counted F, by reason). C5 is answered by B2 change 4.

## B2. The declared changes, the same for every arm (FACTORS-A: four named factors against attempt 3)

Every figure of attempt 4 reads "attempt 3's package plus changes 1 to 4"; the changes are never credited one by one.

1. Proposal-id checklist (D-1147). The last lines of every advice prompt become, for an item with N proposals listed in
   the excerpt's order:
   ```
   THE PROPOSAL IDS (N): id1, id2, ..., idN
   Your "proposals" list must hold exactly these N ids, in this order, one entry each.
   ```
   Files and lines (on a new branch from 02269d72; line numbers at 02269d72; not changed yet):
   a. benchmark/baselines/neg_advisor_prompt.json:7 (`advice.template`): `\n\n{proposal_checklist}` appended after
      `{instructions}`, so the checklist is the prompt's last text for every method. Attempt 3's added sentence at the
      end of line 8 (`advice.instructions`) stays word for word.
   b. neg_advisor_prompt.json, a new key after line 8: `advice.proposal_checklist`, the two lines above as a template
      with the slots `{count}` (twice) and `{ids}` (once); no item value is typed in.
   c. benchmark/baselines/neg_advisor.py:173-174 (`check_config`, advice slots): `{proposal_checklist}` added to the
      slots the advice template must fill exactly once, and a check that `advice.proposal_checklist` is a string
      holding `{ids}` once and `{count}`; a config without it is refused.
   d. neg_advisor.py:304-308 (`render_advice`, the `_fill` call): `{proposal_checklist}` is filled by
      `_fill(a["proposal_checklist"], {"{count}": len(ids), "{ids}": ", ".join(ids)})`, `ids` the item's proposal ids
      in the excerpt's order, from one helper that `advice_schema` (neg_advisor.py:2141, `in_order`) also uses, so the
      checklist and Shimmer's tuple schema can never list different ids or a different order. No proposal: `(none)`,
      N 0. The game form (lines 264 to 274) is not touched.
2. A quote on every entry (D-1150, D-1152: the negotiation quote-check form). Today `basis_quote` is asked only for an
   inferred entry (neg_advisor_prompt.json:8) and is optional in the schema (neg_advisor.py, `proposal`, `basis_quote`
   not required, BASIS_QUOTE_MAX_CHARS 400). Attempt 4's shared instructions ask every entry for `basis_quote`: "the
   exact line, copied from the text above, that your conflict and stance rest on". The schema keeps the key optional
   (an entry without it is unchecked, never refused), so B1 stays the bare model under the same words.
3. A shared "not sure" answer (rule 21). `"not sure"` is added to `CONFLICT` and `STANCES` (neg_advisor.py) and to the
   instruction text in the same words for every arm: "If you cannot tell, write \"not sure\" for that label." The value
   is in budgeted_score.py's NOT_SURE_FORMS (version 2026-12-02.1, "not sure"), so a scored row with it is A, never
   outside the label set. Any other text stays F. The same option for B1, both Shimmer arms and the cloud.
4. One allowance for every arm (C5). Attempt 3 gave Shimmer 4,096 and B1 and the cloud 2,048; system_advice lost 3
   replies at 4,096 and the quote on every entry lengthens every reply. Attempt 4 gives every arm, B1 and the cloud
   included, 6,144 new tokens, read from neg_advisor_prompt.json (`advice.max_new_tokens` and `methods.plain`) by
   `advice_allowance` as now, provided the base model's context holds the build's largest prompt plus 6,144 (checked at
   build, B3 item 6; if not, the allowance is the context less that prompt, the same for every arm, written here before
   FINAL). A reply at the allowance with no readable object is F (format failure) by its reading reason, never A, and
   is counted per arm as "at allowance".

Filled by Python at build time (`neg_advisor.py build`), never by a model or by hand; ids only, no item text added.
Equal on every arm: B1 and system_advice share `advice.template`; the cloud reference reads B1's texts byte for byte.
Nothing else moves: scorer, reading tools, decoding, models and machine type stay attempt 3's. The checklist, the quote
line and the not-sure line were chosen from omission counts, a code read and rule 21; one wording each, no variants
compared, tried on no item before this file. Not taken: binding B1 to the tuple schema (no longer the bare model); a
second call for missing ids (B1 no longer one call an item). Honest limit: the checklist can lower B1's omissions, not
bring them to zero.

## B3. Items: not used before (D-1151)

1. S1, the set: S1-V, v2val_1, 40 items. Decided by the supervisor for Seckin under his standing order (no questions,
   decide and proceed), G-20261202-1217 at 12:17 +0300 ("Option A, the ready 40-item validation set"), confirmed by
   Seckin through G-20261202-1218 at 12:18 ("Seckin confirms Option A"); recorded as D-1155. The 750 limit (D-1164,
   D-1191) holds as B10 words it: cloud items are cut first; B1, QS and QSR are never cut. Both options were items on
   which no system has run; the 36 v2dev_1 items of attempts 2 and 3 are not in the headline set.
   - S1-V (recommended): the validation set v2val_1, 40 items, 10 per party structure (D-1109 set rule), already
     generated (GEN_API11, 7.62 USD) and labelled by Opus and Haiku (six batches, D-1118). No new generation or label
     money. Conditions: D-1108 holds, so the development bar is written into the companion record and committed before
     this file is FINAL; attempt 4 is then the validation reading of the four arms, read once against that bar
     (one look); nothing in B2 or the arms changes after the bar. Cost of the option: the validation set is spent on
     this reading; a later validation needs a new draw. It gives D-1150 what it asks: evidence on items not yet used.
     The development bar is written: NEG_SCALE_AND_BAR_VALUES_20261129.md, commit 378383c8, file SHA-256
     af11b2c7707a0f39107adcb5fd91cd2421ee4f408f5b5b5005922a93b4ee0a42 (D-1157), built by the dated file's section 5
     from attempt 3 on the 36 v2dev_1 items (bar_S M1 52.07, M10 -19.53, M4 -32.31; on M10 and M4 the binding
     condition is the D-842 margin). The Shimmer arm read against it is QS, Shimmer (quote-checked) (D-1158); the bar,
     the margin, the factor 0.5 and every other rule are unchanged, every QS figure is marked "selected on these test
     sets" and the share of QS labels taken from B1 stands beside each figure. v2val_1's own scale (section 9 step 6),
     from role S's counts (no model output), before FINAL:
     - M10 and M4 (companion record commit 69c203df, file 5887aaad; RULE_CEILING_KEPT40_R2.json sealed 784f5237; tool
       3fd82bac, bound f16924b8, keptcheck 2fc95a53; 254 rows on the 40 kept items): M10 floor 0.352, ceiling 0.663
       [0.611, 0.722]; M4 floor 0.417, ceiling 0.667 [0.603, 0.731]; undecidable share 0.228 (under the 0.25 cap), so
       the full score is all rows with the decidable-rows figure beside.
     - M1, M5, M2 and RL floors (role S S_V2VAL1_FLOORS, 2 Dec 13:59, v2val1_floors.py 6f84ac61, FLOORS_KEPT40.json
       SHA-256 36e0e1ffa0255190000f5b90c873f2e91894ffad5c1703ec7a7db59ebd2a12fb, 40 items, 254 proposals, joined id
       digest da40d1cf): M1 floor 0.210 [0.194, 0.226]; M5 0.606; M2 0.274; RL 0.903.
     - M1's ceiling: no v2val_1 label ceiling exists, by the bar's own definition. NEG_SCALE_AND_BAR_DATED_20261129.md
       section 2.2 declares that the label ceiling (M1, M5, M2, RL) exists only on the pilot, the only labelled first
       round, and "is carried to v2dev_1 and v2val_1; their floors are computed on their own keys". The development bar
       was scaled that way (role S S_DEVBAR_VALUES: M1 ceiling 0.920203893175726 with the v2dev_1 floor, health
       fbaf57fa). So M1 on v2val_1 is scaled with v2val_1's own floor 0.210 and the pilot's label ceiling 0.920,
       carried, and every scaled M1 figure is marked "M1 ceiling carried from the pilot (section 2.2)". M1 is not
       reported unscaled: the half-gap condition is defined in scaled points only, and an unscaled M1 would leave QS's
       M1 bar reading undefined.
     - The health file nat4_rows.py reads (`--health`, `--expect-health-sha256`), holding these floors and ceilings in
       ndev22_health.py's form: no role S hand-back holds one for v2val_1. It is produced by role S request
       REQUEST_ROLE_S_V2VAL1_HEALTH (to be placed by the lead): ndev22_health.py ed550521 on the 40 kept items, with the
       M1, M5, M2 and RL floors of FLOORS_KEPT40.json 36e0e1ff, the M10 and M4 floors and rule ceilings of
       RULE_CEILING_KEPT40_R2.json (sealed 784f5237), and the pilot label ceilings carried as above; hand-back its
       SHA-256, counts and figures only, no model output. SHA-256 (role S hand-back S_V2VAL1_HEALTH, 2 Dec 16:58, request
       REQUEST_ROLE_S_V2VAL1_HEALTH at commit 696e0831; v2val1_health.py dc5a632c running ndev22_health.py ed550521;
       exit 0, head equals bound, clone clean before and after, tool hashes equal; 40 kept items, joined da40d1cf, sorted
       7a78c82d; cross-checks equal: M1, M5, M2 and RL floors equal FLOORS_KEPT40, label ceilings equal HEALTH_DEV36):
       HEALTH_VAL40.json a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677 (sealed and copy digests
       equal), held by `--expect-health-sha256`. Health as the file reads it: M1, M5, M2, M10 and M4 healthy; RL
       unhealthy (H2 narrow on the dev 22, H3 a feeding field below the agreement bar), said beside every RL figure.
     Disclosed: the lead saw v2val_1 pooled labeller figures (kappa, ceilings, unread counts) on 30 Nov (Breach line
     16:21); no key, label or system result.
   - S1-N: a new development draw v2dev_2 under the v2 card rules (config/neg_synth_v2.json and
     config/neg_synth_small_calls_v2.json as at the bound commit), seed (none: S1-N was not chosen, D-1155), a new card
     folder disjoint from v2dev_1, v2pilot_1 and v2val_1 (role S checks by digest), the D-1109 set rule with 4 or 6 per
     structure (16 or 24 items), shortfall reported never filled; generated through the GEN_API path and labelled
     under a dated label pre-registration like the v2val_1 one. Measured unit costs: generation about 0.19 USD a kept
     item, labelling about 0.62 USD a kept item. Money: B10.
   The item ids are listed only by role S in a request answer (ids to role S's own set record, digest only to the lead);
   the lead never opens an item, card, key or label.
2. Smoke: 4 items of v2dev_1, positions 9 to 12 (attempt 3's c1 and c2 returned no reply for them, so no reply of any
   arm exists; item-id digest of the 36 abd61cf1...). The smoke is mechanical only (B6) and its rows are scored on
   their own line, never in the headline set, so no headline item is spent on the smoke.
3. Chunks: the headline set ordered by the SHA-256 of the id (UTF-8), ascending, 4 items a machine in order (S1-V: 10
   chunks; S1-N: 4 or 6). Every item runs in every arm.
4. Panel-labelled items (D-1149): this round's escalation batch comes from attempt 3 and the public benchmarks, so no
   attempt 4 headline item can be in it; role S confirms by count at the build (items of the headline set in
   ESCALATION_ANSWERS.md, expected 0). A count other than 0 refuses the launch (review 3). Attempt 4 uses no panel
   label as an example in any prompt.
5. The prompts build at the bound commit (role S, by external/s05/NEG_ATT4_LIGHT/nat4_build.py and nat4_stage.py,
   pinned in B12): config_sha256 differs from attempt 3's 3a0bef3b... and equals the builder's from the new
   neg_advisor_prompt.json; per arm and chunk items digests; smoke; cloud; token sum and maximum per arm against
   24,000 (the retrieval arm's prompts are the longest; over 24,000 refuses the build, B4). These build values are role
   S's, recorded in DECISIONS.md at the build hand-back, not in this file. Script SHA-256 (committed bytes at the bound
   commit 87541262, the one digest per file of B12): builder benchmark/baselines/neg_advisor.py
   5ca3d1e1cc6e0a0878cecb9cb0075be4545e3a8def67b40712561d52e76e81ab with benchmark/baselines/neg_advisor_prompt.json
   c2219de9fe7b50d3e59716ebfc5f08ca578e842a606533f76d76df8708aa7df7 and the QSR config
   benchmark/baselines/neg_advisor_prompt_qsr.json 7a0fa11e40efdb5b7d1d36ad75e627d6a8534abc6a9a3ceeba97600ca22c6910;
   retrieval record benchmark/baselines/neg_retrieval.py fce52e0a2bd0e0f074261c7d4b67d76a0253a51a365c843a5054d8c0d4fcce32;
   quote gate benchmark/baselines/neg_quote_gate.py eb156b85fe7ebcbff6c32e4bf3e756e1ca3c2defaf62b27ca65fda789b4bb33c;
   scorer tools/score_neg_advisor.py unchanged b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92 read
   through the rows tool of B7.
6. The base model's context length against the largest prompt plus 6,144: the producer's 32,768 positions hold the
   24,000-token prompt budget plus 6,144 (30,144), checked against the cached model config and enforced by
   neg_advisor.check_config at 87541262 (B2 change 4); the largest actual prompt per arm is role S's count at the build
   (item 5 above).
7. Attempt 3's replies are scored under D-1143 on their own line; none is compared with attempt 4's.

## B4. Arms (rule 1: Shimmer runs on the open model only; the cloud is never part of Shimmer)

| Arm | What it is | Role |
|---|---|---|
| B1 | group b1, the bare base producer, one call an item, the B2 form | comparison |
| Shimmer (quote-checked) (QS) | system_advice plus system_audit at the new commit: Python's system step on the pure system_advice reply first (B5), then its entries composed with B1's by the quote rule below | headline, the one Shimmer arm with a claim verdict (D-1150, D-1158, D-1174) |
| Shimmer (quote-checked) plus retrieval (QSR) | as QS, with the retrieval record below in its advice prompt; the same step, then composed with the same B1 replies by the same rule | second Shimmer arm, indicator only (D-1151, D-1174) |
| Cloud reference | cloud_reference_b1.py on the new B1 texts, live model id recorded | descriptive only |
| Pipeline alone (information line) | the QS system_advice replies after Python's system step, not composed with B1, from the same replies | information only, labelled "pipeline alone, not a Shimmer claim" (lead decision of 13:30) |

Plain Shimmer is not an arm (D-1150 point 4: frozen baseline only, no new runs). The pipeline-alone line is not plain
Shimmer and not an arm: no new call, the same QS replies read without the quote rule, printed once per measure with its
label, never in a difference, a verdict or a heading. Shimmer+LoRA is not run (attempt 3 A3: the advice form loads no
group on the adapter's base model).

The quote gate, per entry (Python only, no model; benchmark/baselines/neg_quote_gate.py): an entry of a Shimmer reply
passes when its `basis_quote` is non-empty and, after one whitespace collapse and Unicode NFC on both sides (no other
change, no case folding), is a substring of the item's source text as rendered into that arm's prompt, and is long
enough. The source text is exactly the prompt's slots `{mandate}`, `{positions}` and `{articles}`, and for QSR also
`{retrieved}` (neg_quote_gate.QUOTE_SLOTS; the indexes, the trades and the instructions are not sources, correcting the
first draft's list); when a QSR entry names a passage in `cites`, the quote must be in that passage. Long enough: at
least 5 words (neg_quote_gate.MIN_WORDS; whitespace words after NFC), or a shorter quote that is a whole line of
one of those slots (or the whole text after that line's first ": "); a shorter quote otherwise fails as `too_short`.
Otherwise the entry is "not checked". Pass counts are printed per arm by quote length in words (1-4, 5-9, 10-19, 20+),
beside the reasons (passed, empty_quote, not_in_source, too_short, cited_passage_unknown, not_in_cited_passage,
no_entry).

The quote rule, per proposal id, here called rule (dN) (the negotiation form of the (d) rule of
benchmark/baselines/quote_read.py `build_quote_arm`, lines 233 to 277, SHA-256
dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc; named apart so it is never read as B6 item 1 (d)),
applied to each scored label (conflict and stance) of the entry:
- the Shimmer entry is unreadable (missing, outside the label set, no object): B1's label if B1's is readable, else F;
- Shimmer and B1 readable and different: Shimmer's label if the entry passed the gate, else B1's;
- otherwise (the same, or B1 unreadable): Shimmer's label.
A "not sure" label is readable on both sides and takes part in the rule like any label. Every composed entry carries
`from` (shimmer or b1) and `quote_checked` (true or false); an entry kept from Shimmer without a passed gate stays
visible and marked "not checked by Python" (HONEST-OUTPUT-A). Counts per arm: entries, passed, not checked, rule
applied, kept Shimmer, took B1, each split right and wrong after scoring, and the exact sign test, as quote_read prints.

The retrieval record (QSR only), per proposal id, built by Python at build time from the item's declared structure
(NEG-STRUCTURE-A: red-line sources and document layers are read in Python), never by a model, no embedding, as built
in benchmark/baselines/neg_retrieval.py: (a) the earlier draft of the proposal's wording, the one round-before version
the v2 build carries under `earlier_wordings` (D-1018), by proposal id (role S's `neg_retrieval.py earlier --set` and
`neg_advisor.py build --earlier`); (b) the advised party's positions marked RED LINE on the proposal's article (on its
number or the whole article), newest round first, and for a red line whose declared source is `earlier_rounds` the
party's positions on record on the same article and proposal in the rounds before it, newest first. A text already
taken is not taken twice. At most 3 passages a proposal and 1,200 characters a passage (cut after the last sentence end
by form within the cap, READER-GAPS-A; a text with no sentence end within the cap is refused on the record, never cut
mid-sentence), in declared order; each passage carries an id `R<proposal>.<n>`. The block "RETRIEVED PASSAGES" sits
before the instructions; a proposal with none shows `(none)` and is counted. Budget: when a prompts file has a
retrieval group, the build counts every advice prompt with the build's token counter, writes the counts as an
`advice_tokens` record, and a prompt over 24,000 tokens (neg_advisor.TOKEN_LIMIT) refuses the whole build with nothing
written: no passage is trimmed to fit, and the refusal goes to the lead. The instruction text is the same for every arm (one shared sentence:
"cites: the id of a retrieved passage your quote comes from, when passages are shown; else leave it empty"); `cites`
is an optional key in every arm's schema. Items with an empty record for every proposal: role S's count at the build,
recorded in DECISIONS.md with the build values (counts only); QSR on them equals QS's form with an empty block, said beside QSR's figures.

Provenance checks exact as attempt 3 A5 (b) to (d), strings filled from config/final_models.json at the bound commit 87541262
(SHA-256 5aab881b25efdd4b6644e0c38253dbbd3d57dc6c7216f63cffb43c7b97406ee7; expected unchanged from 02269d72: b1
`bdd404162d94997f390efbfa660eb3f21cbbc81d:99b85155b7bb40344d8c3938c8ec1147b27028804bca5d2e5559cb8e6533747d`,
system_advice the same plus `+adapter:8354d6545272399ea6771f1a6b560309e882fd7348f5c2be9cbd1bab01160703`; role S confirms
them at the build, recorded in DECISIONS.md); system_audit the 4-bit build of the registry's auditor as attempts 2 and 3 loaded it.

## B5. Composition order and what is never done

QS and QSR are composed after all replies of an item exist, from the saved replies, by one script (B12 item 5), the same
B1 replies for both. No reply is rewritten; the composed rows are a new file beside the replies. No Shimmer reply is
called again and no second B1 call is made.

Order per Shimmer arm (lead decision of 13:30 on review 1 gap 3 and R7):
1. Python's system step on the pure system_advice reply with that reply's own system_audit: score_neg_advisor's
   `system_python`, then `withhold` with the audit (as attempts 2 and 3 read Shimmer). An entry the step withholds or
   refuses is unreadable from here on. A label Python writes is kept, its piece marked `conflict_written_by: python`.
2. The quote rule (B4) composes the stepped reply with B1's reply, entry by entry, on the items present.
3. The composed reply is scored with no second system step (the scorer's step is the identity for the composed arm;
   the known sample still reads through the real step).
The source of every scored label (shimmer, b1, python) and the share where Shimmer and B1 agree are read from the
scored reply (D-1174 point 4). The pipeline-alone line is step 1's output scored without step 2.

## B6. Smoke go: mechanical only

1. Go per arm, by script from the smoke's records only, written to DECISIONS.md with its time before any chunk reply
   is opened: (a) provenance exact (B4); (b) every smoke item has a reply record whose object reads (no_reply 0);
   (c) the NEG-READING-A known sample passes, extended by one row each for "not sure" (read A) and a quote-gate pass
   and fail; (d) the oddity alarm is silent; (e) the retrieval block is present in every QSR prompt and absent from
   every other arm's. Coverage per arm is printed and recorded, never a gate. Tool and SHA-256:
   external/s05/NEG_ATT4_LIGHT/nat4_smoke_go.py d49d6bad49355707b78dcc476476154b7c6ac17b763ce8a2f4db48b1da72cab7, its
   fixture proof test_nat4_smoke_go.py 36f02cef83ca3b8138c4e340f8db4d8b8e7aa366cd8821c7c00d7980e167a5c6 (12 checks:
   the go case and one failing case for each of (a) to (e)). The tool writes one output file with a go value and its
   reasons per arm; that file's SHA-256 is written to DECISIONS.md with the go, and nat4_rows.py reads each arm's smoke
   result from that file held to that digest (`--smoke-go`, `--expect-smoke-go-sha256`; an arm missing from it
   refuses the scoring), never from a typed word (review 3 item 7).
2. On a mechanical no-go of any arm: no chunk machine and no headline cloud run is launched, the smoke machine and the
   cloud smoke stop; all replies that exist are still scored under rule 20 with the gate line beside each figure (B7).
3. No reply of any arm is left unread because of a smoke result (rule 20).
4. The smoke runs first on its own machine, and its go is written to DECISIONS.md before any chunk machine is
   launched (lead decision of 13:30, replacing the first draft's launch at the same time): a no-go launches no chunk
   and no headline cloud call, and the smoke's replies are still scored (rule 20). The headline cloud run starts only
   after the go is written, with the chunks. The read time (B9) is rechecked against the chunk launch time once the go
   is written.

## B7. Scoring under rules 20 and 21

Every arm on the headline items gets a number; every row with no answer counts wrong; gate results stand beside
figures, never in their place (rule 20).

1. Order: (1) NEG-READING-A known sample first; (2) rows per arm and measure by the rows tool (nat3_rows.py SHA-256
   b6d5d1de... extended for "not sure", the quote rule and the four arms: successor
   external/s05/NEG_ATT4_LIGHT/nat4_rows.py 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1, which wraps
   attempt 2's nat2_score.py 7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d unchanged and holds the
   code tree files it reads to their B12 digests), one row per key proposal
   the measure scores (M1, M4, M10), on every headline item, an item with no reply a row too; (3) rows mapped to C, W,
   A, F by budgeted_score.py's `outcome_from_reason` (correct C; wrong W; abstain A, only a NOT_SURE_FORMS value;
   empty, refused, unparsed, missing, outside_label_set and at_allowance F; the label set is the scorer's own, M1's
   neg_advisor.CONFLICT, so a label outside it is outside_label_set; at_allowance only for a reply with no readable
   object whose output reached the allowance, never for a readable reply; the cloud's at_allowance from its recorded
   stop_reason (cloud_reference_b1.py stop_reasons.json, `max_tokens`), printed apart from the local arms'); (4)
   budgeted_score.py score
   (benchmark/baselines/budgeted_score.py SHA-256 a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34;
   checks budgeted_score_checks.py e3b53c31...) per arm and measure, rows named by `budgeted_score.negotiation_row_id`,
   seed 20261202 (written before launch, the seed of every rule 21 round of 2 Dec), the rows-to-budgeted adapter
   external/s05/NEG_ATT4_LIGHT/nat4_budgeted_rows.py 4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88
   (budgeted_score.py beside it at a668d50f; at_allowance is F, printed apart); (5) the scorer's own figures beside;
   (6) G and bar_S.
   How nat4_rows.py reads (fixture proof external/s05/NEG_ATT4_LIGHT/test_nat4_rows.py
   57ad7304dd4ce13882d76a45f75a5372a50d2b5bf635248a6fda94331b3627fb, ten cases and a neutralise, fail, restore run):
   - first tools/neg_reading_att4.py check on config/neg_reading_sample.json (the shipped cases plus the "not sure"
     and quote-gate rows); a failure exits 5 before any input is read; nat2_score.py runs the shipped check again,
     through the real system step;
   - the inputs: role S's manifest, held to `--expect-manifest-sha256`, which is the fetch snapshot's digest written
     to DECISIONS.md with the fetch time before scoring. The read-time snapshot is the one fetch begun at the read time
     (B9), after which nothing is added to it: an answer that reaches the store after that fetch belongs to the late
     line (rule 13: `--line read-time` for that snapshot, `--line late` for a later one, printed on its own line). The
     scoring request to role S is placed at the read time; no count of any attempt 4 reply is opened before it. The
     health file to `--expect-health-sha256` (B3 item 1), the bar file to `--expect-bar-sha256` (the bar is required:
     no bar file refuses the scoring), the smoke go file to `--expect-smoke-go-sha256` (B6 item 1), and
     `--cloud-cut none|cut` as recorded at launch (B10); every prompts and answers file held to its SHA-256, each
     answers file to its own prompts file's digest;
   - per Shimmer arm, the B5 order: Python's step on the pure system_advice reply, then the quote rule with B1 by
     neg_quote_compose.py (36bcbf59), on the items present; the same B1 answers for both (refused otherwise);
   - missing and partial chunks (rules 20 and 13): a chunk whose answers file the manifest gives as null never ran;
     a partial answers file holds the items that finished. Neither stops the run: every absent arm row is scored as
     missing (F), an absent B1 reply makes the Shimmer entry's B1 side unreadable, and the count of items not finished
     is printed on the line;
   - the scorer's figures through nat2_score.run, once with QS and once with QSR as the scorer's system arm, the
     scorer's own system step off for the composed reply (B5 step 3); B1, the cloud, G and bar_S must read the same in
     both runs; a third run with the step on scores the pipeline-alone line (B4), printed "pipeline alone, not a
     Shimmer claim";
   - the oddity alarm (NEG-READING-A) is counted on the rows that are not "not sure" answers: M10 rows not answered for
     a reading reason over the M10 rows minus the A rows, against neg_reading_check.ODD_SHARE, with the A count printed
     beside it. The shipped alarm, which reads a "not sure" stance as stance_not_declared, is recorded as
     `reading_alarm_shipped` and decides nothing; either way the figure is reported (rule 20);
   - coverage against D-871's 5 percent line is computed on the non-A M10 rows (rows not answered over the rows minus
     the A rows), with the A count beside it;
   - per Shimmer arm and measure, the source of every answered label (shimmer, b1, python), the share taken from B1
     (D-1158) and the share where Shimmer and B1 agree (D-1174 point 4), beside every QS and QSR figure;
   - with the bar file (B8), the S1-V reading per Shimmer arm and bar measure.
2. Headline per arm and measure: BA = C / (N - min(A, 0.05 N)). Beside it always: coverage, selective accuracy,
   escalation rate, strict accuracy, effective reliability, format failure rate (with "at allowance" apart), BA at
   budgets 0, 5 and 10 percent. Abstention is now possible in every arm (B2 change 3), the same option for all. BA
   never sets a verdict: the verdicts of B8 read the scorer's figures only.
3. Beside BA, the scorer's pre-registered figures (`item_parts`, `FIGURES`, unchanged): M1 (T1), RL raw (T2), M4 (T3),
   M10 (bar measure), 95 percent BCa cluster bootstrap, items as clusters, 2,000 resamples, seed 20261113; the D-872
   chance test beside every label figure. All-rows lines, every not-answered row wrong, with QS minus B1, QSR minus B1,
   QSR minus QS and QS minus cloud, paired BCa, worded as indicators. Beside them, information only: the same
   differences on rows both arms answered (n of N). Part of QS's and QSR's coverage is B1's by the quote rule; the
   took-B1 counts are printed beside every Shimmer figure.
4. Gate lines, one per arm, beside every figure: `gate: smoke mechanical go|no-go (<check>); coverage <share>
   over|within the D-871 5 percent line (non-A rows, A <n>); oddity alarm on non-A rows silent|raised; read time
   met|missed (<n> items after it); reported under rule 20`. Exactly three conditions fail an arm's gate: (a)
   coverage over 5 percent on its non-A rows; (b) a smoke mechanical no-go (B6); (c) the oddity alarm on its non-A
   rows. The read time is printed, never a gate condition (rule 13 puts late items on their own line). An arm whose
   gate failed keeps every value computed and printed, and its verdict word carries " (gate failed)": "claim (gate
   failed)", "indicator only (gate failed)", "not reached (gate failed)", "no bar (gate failed)", and for G and bar_S
   the verdict the same way, one gate line beside it. This one form is the code's (nat4_rows.py `gated`).
5. Model plus human (rule 21 and its addendum, D-1149): the headline groups are per bar measure and arm
   (`negatt4-M1`, `negatt4-M4`, `negatt4-M10`); the pooled group `negatt4-all` is information only, scored apart, its
   batch and key never used. The escalation draw comes from the per-measure groups only: budgeted_score.py draws the
   excess abstentions beyond the free 5 percent, seeded, per arm and group, and nat4_budgeted_rows.py `cap-batch`
   keeps at most 30 per arm in total over the three groups (a seeded order, a row taken only while every arm it counts
   for stays at or under 30; rows kept byte for byte); these go blind (item and row ids and a neutral question only)
   to docs/loop/private/ESCALATION_QUEUE.md for Seckin, as rule 21 says: one small blind batch per read, plain Turkish,
   one line per item. No AI panel answers attempt 4's queue (lead decision on review 3 item 8). Team = (C + A h) / N
   with a Wilson 95 percent interval on h, computed only from Seckin's answers, the source written "human (Seckin)";
   until he answers, Team is not computed and the line says so beside BA. Team is never called the model's own score.
   The key file stays private.
6. S1-V only: the read is the one validation look, against the development bar written before FINAL (B3 item 1).
7. Scored by script as each item finishes into one file; the table at the read time in one command (rule 15). Nothing in
   this file, the set, the prompts, the reading, the quote rule or the scorer changes once any attempt 4 reply exists.
8. Every results table heading of attempt 4 reads: "Negotiation attempt 4, v2val_1 (40 items): the beta's final
   negotiation measurement (Seckin 12:17, G-20261202-1218; D-1155). Negotiation is the main measure; the public
   benchmarks are a no-harm check. Shimmer (quote-checked): selected on these test sets (D-1150)." The Shimmer arms are
   named in every table "Shimmer (quote-checked)" (QS) and "Shimmer (quote-checked) plus retrieval" (QSR), rule 11's
   headline name (replacing D-1171 item 6's "quote-checked Shimmer", review 3), with the pipeline alone and the bare
   model (B1) beside, as rule 11 asks; plain Shimmer appears in no table (no e9cccd28 figure exists on these items).
9. A cloud cut (B10): any cloud item cut gives QS "no claim (cloud cut)" on every bar measure (nat4_rows.py
   `--cloud-cut cut`), the cut count beside; the cloud's figures are still printed on the items it ran.
10. One declared not-sure form for every arm (rule 21; G-20261202-1615, D-1200): B1, QS, QSR, the pipeline-alone line
    and the cloud all read the same instruction sentence (B2 change 3: "If you cannot tell, write \"not sure\" for that
    label."; the cloud reads B1's prompt texts byte for byte, QS, QSR and the pipeline-alone line come from
    system_advice under the same `advice.instructions`), the same label value (`"not sure"`, in neg_advisor's
    ADVICE_CONFLICT and ADVICE_STANCES for every advice schema and parse) and the same reading: a scored row is A when,
    and only when, its label is a budgeted_score.NOT_SURE_FORMS value (budgeted_score.is_not_sure, nat4_rows.py's
    `abstain`). QS's abstain path is open: a composed QS label counts A exactly when the label the quote rule (dN)
    keeps is "not sure", which happens when (i) Shimmer's stepped entry says "not sure" and B1's label is the same or
    unreadable; (ii) Shimmer says "not sure", B1 has a different readable label, and Shimmer's quote passed the gate;
    or (iii) Shimmer's entry is unreadable (missing, withheld or refused by Python's step, outside the label set, no
    object) and B1's label is "not sure". A Shimmer "not sure" that differs from a readable B1 label and whose quote
    failed the gate takes B1's label and is scored as that label, not A. QSR the same with its own replies; the
    pipeline-alone line counts A when its stepped label is "not sure". The form is equal for every arm in this
    pre-registration; if a build or a reading shows an arm cannot take it (for example an arm whose replies cannot
    carry the value), that arm's budgeted figure is still printed with the note "arms not under equal conditions" and
    it is not the main comparison.

## B8. Verdicts and alpha lines (Annex A section 8, unchanged in substance)

G (cloud minus B1) and bar_S for M1, M10 and M4 from the read-time line only; the set's health (v2val_1's floors and
ceilings, role S's counts) is the file named in B3 item 1, held to its digest. QS and QSR read against B1 and the
cloud under S1-V against the written bar (D-1157, D-1158, D-1174); the bar file is required (nat4_rows.py refuses the
scoring without it): nat4_rows.py --bar reads, per Shimmer arm and bar measure, D-842 with both sides against the validation figures on the same 40 items (the
raw figure at least 0.10 above B1's v2val_1 figure and at most 0.10 below the cloud's v2val_1 figure; D-1174 point 1,
D-1105 for the cloud side), with B1_dev, cloud_dev and bar_S printed beside, and the half-gap bar (the figure scaled
with v2val_1's own floor and ceiling at least bar_S); both: "claim", one: "indicator only", neither: "not reached", no
bar_S: "no bar". Only Shimmer (quote-checked) (QS) gets a claim verdict (D-1158, D-1174 point 2); QSR's reading is
printed as "indicator only, second arm" whatever its sides read. Under a failed gate the verdict word carries
" (gate failed)" (B7 item 4; D-1174 point 3). The bar file (bar_S, B1_dev and cloud_dev per measure, copied from the
companion record at af11b2c7, bar_S at full precision from role S's S_DEVBAR_VALUES) is written:
external/s05/NEG_ATT4_LIGHT/bar/NEGATT4_BAR.json, SHA-256
f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a (M1 bar_S 52.0702, B1_dev 0.261, cloud_dev 0.886;
M10 -19.5318, 0.213, 0.369; M4 -32.3120, 0.222, 0.410), held by `--expect-bar-sha256`. A cloud cut gives QS "no claim (cloud cut)" (B7 item 9). The budgeted figures (BA and the
rule 21 lines beside it) compare arms only under the one not-sure form of B7 item 10 (D-1200); an arm marked "arms not
under equal conditions" there is printed but is not the main comparison, and no verdict reads a budgeted figure (B7
item 2). The v2val_1 item-id list digest the
run is held to (`--expect-ids-sha256`, nat2_score.item_list_sha's form: the sorted ids, one per line, UTF-8):
7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c, role S's `kept_sorted_sha256` in FLOORS_KEPT40.json
(v2val1_floors.py's ids_sha, the same form; the joined digest da40d1cf is the labelling count's digest in step order,
a different form).
Alpha line
beside every Shimmer figure (rule 19;
D-891, seen items, strict): M1 0.987 [0.964, 0.998]; M4 0.429 [0.344, 0.533]; M10 0.473 [0.403, 0.561]; RL none.
Below the alpha line is "not enough" whatever the intervals. Comparisons with alpha are across sets and said to be.
The alpha lines are scorer figures, not BA; BA has no alpha line and none is invented.

## B9. Machines, read time and run path

- Launch only after AL1 has closed (D-1193): no attempt 4 machine is requested while an AL1 machine is up.
- One smoke machine and one machine a chunk of 4 items (S1-V 10 chunks h01 to h10 and the smoke), each gpu_1x_a10.
  The A100 fallback is refused (review 3 item 1): a chunk whose A10 start is refused waits for A10 capacity, one
  retry after 60 s and then in the next wave; no other type is used, so every machine has one price. The smoke first;
  its go written (B6 item 4); then the chunks in waves of 3 machines, 60 s apart (rule 27), about 4 minutes for the
  10. A chunk the guard refuses (B10) waits and is launched when the guard passes, in its fixed place in the order;
  the read time is then rechecked as below. Which chunks run is fixed now (all 10, in the B3 item 3 order) and is
  never chosen after any reply exists. The retry of a refused machine start is infrastructure, not a call retry. No
  model call is retried in any arm (B1, system_advice, system_audit, the cloud: the cloud negotiation form runs with
  max_retries 0); a resume only sends calls never sent, never a call that returned. A chunk not started counts not
  answered on the read-time line.
- Timing per machine (D-1207, replacing D-1196's `--hold-minutes 60 --run-minutes 40 --item-minutes 7`, which would
  cut every staged item). What N limits: light_remote.py (`stage_run`) runs each staged light-path item and arm as one
  process under `item_timeout_seconds`, which is `--item-minutes`; a process past it ends with exit 124. Each machine
  holds two staged items (nat4_stage.py): `<chunk>_qs` (groups b1 and system_advice for its 4 negotiation items, 8
  prompts, with the derived system_audit) and then `<chunk>_qsr` (system_advice under the QSR config, 4 prompts, with
  its audit), one after the other, both in the B1 slot. So N limits one staged item of 4 negotiation items, not one
  negotiation item. light_run touches STOP at the run deadline (no new staged item starts) and waits 2N + 5 minutes
  for the one in hand (light_run.py `late = ... item_minutes * 2 * 60 + 300`); hence the rule run + 2N + 5 <= hold.
  Measured basis (attempt 3, the same staged shape: one staged item holding b1, system_advice and the audit for its
  items, B1 2,048, Shimmer 4,096; output/light_runs/light-20261201T23*-02269d72, run_results.json exit and seconds and
  status.json stage seconds only, every run exit 0; c1 and c2 never started): smoke 4 items 803.4 s (200.8 s an
  item), c3 5 items 1,042.2 s (208.4), c4 5 items 1,358.8 s (271.8), c5 6 items 2,096.2 s (349.4), c6 6 items
  1,720.4 s (286.7). Set-up on the machine before the run stage at most 330 s (weights 226.6 s, env 101.9 s, smoke).
  Scaling to attempt 4 (stated, an upper bound): the slowest item, 349.4 s, split by attempt 3's own estimate (B1
  about 82 s to Shimmer about 164 s an item, attempt 3 prereg) into 116.5 s B1 and 232.9 s Shimmer with its audit;
  each part scaled by its allowance ratio to 6,144 (B1 x 3 from 2,048, Shimmer x 1.5 from 4,096), as if every reply
  grew in proportion to its allowance (the checklist and the quote on every entry lengthen replies; attempt 2's
  largest replies were 568 of 2,048 and 1,293 of 4,096); QSR's Shimmer part a further x 1.1 for its longer prompt
  (the retrieval block). Per negotiation item: QS 698.7 s, QSR 384.3 s; per staged item of 4: QS 46.6 minutes, QSR
  25.6 minutes. Margin: N is 1.2 x the QS staged item, 56 minutes; the run window covers the set-up and both staged
  items, 5.5 + 46.6 + 25.6 = 77.7, so 78 minutes; D-1207's rule would give hold 78 + 112 + 5 = 195 minutes, whose
  worst case at caps does not fit under 750 (B10). Decided (D-1210, lead, 2 Dec 17:21 +0300, option 1 of the launch
  steps file section 4): every attempt 4 light_run machine, the smoke and h01 to h10 alike, runs
  `--hold-minutes 114 --run-minutes 78 --item-minutes 56`. The hold is sized so that the guard deadline covers the
  longest time light_run follows a machine, in place of run + 2N + 5 <= hold: the guard deadline is launch plus
  cap / 1.29 hours less 10 minutes, about 1.95 x 114 - 10 = 212.3 minutes, and the longest follow is 12 start-up
  (launch request, activation, ssh, upload; measured at most 6.5 on attempt 3) + 78 run + (2 x 56 + 5) items in hand
  + 4 return and termination = 211 minutes (PLAN_750 section 1's controller bound). The hold is the guard's forecast
  basis only; the cap (1.5 x forecast) pays for the late window when it is used. No code change and no re-pin follow
  from it. Fixed before FINAL, never chosen after any reply exists.
- B1 component reason (D-1207): under the declared system quote_checked (config/shimmer_system.json dc83e722..., the
  same blob at 87541262 and at the lead tip), light_run's `system_decision` refuses a one-arm run without
  `--component REASON` (checked at the lead tip, below). Every attempt 4 light_run machine runs `--arms B1` (the replay
  pass carries groups b1 and system_advice in the B1 slot, as attempt 3's plan.json arms ["B1"]) with
  `--component "attempt 4 B1 arm, bare model (D-1196)"`, the same text on every launch, recorded by light_run in
  plan.json and light_run_summary.json (`system.mode` component, `system.reason`).
- Run path (D-1207, as D-1206 for ContraDoc): tools/loop/light_run.py and tools/loop/light_remote.py run from the main
  checkout at the lead tip, not from the bound tree, because the bound tree's light_run imports that tree's
  tools/loop_budget_guard.py, which reads that tree's config/loop_spend_limits.json (D-1127, 700). Pinned to their
  blob SHA-256 at lead commit 4a59437f (`git show 4a59437f:<path>`): light_run.py
  fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde, light_remote.py
  749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55 (the same blob as at 87541262). The guard they
  import is the lead tip's tools/loop_budget_guard.py 4d45852278c30383182eec8234a71076a81300a628fc3eaa3d29c1b912220bd6,
  reading config/loop_spend_limits.json 1158d490737ef0f8a5e8ff84acf038889d256baf898b06adbfa769add3b40f55 (D-1164,
  ceiling 750) from the lead tree at call time. The items and the shipped code still come from bound commit 87541262:
  light_run is given `--commit 87541262f11a53cb367f3015f8b208c9a64a3968` and ships that commit's blobs
  (`code_package(commit)`), and the staged items are built at it (B3 item 5). Checked at the lead tip (2ca6648f
  and 4a59437f, the same light_run.py blob), 2 Dec 17:12 to 17:15, no launch: `--commit 87541262` resolves (a staged development run has no ancestor rule; 87541262 is on
  negatt4/form and is not an ancestor of the lead tip); without `--component` a B1 run is refused, with the reason
  above it is admitted (mode component); the issue #348 late-finish fix 027ec081 is an ancestor; light_run.py differs
  from the bound copy dabe3d1d only by the sealed-set variant code (8ca8e6dc, 4e444905), which a staged run does not
  reach. A launch from other bytes refuses. The pins at 87541262 (light_run.py dabe3d1d...) and the 19a81045 note are
  void. A `light_run.py fetch` per run is scheduled as the fallback at launch plus 5 + run + (2N + 5) + 1 minutes
  (D-1132; boot and upload, the run window, the items in hand, margin), 201 minutes at the D-1210 values; pin and
  install.lock as attempt 3 A1, a new staged folder per arm.
- Role S steps and their machines (no model on the laptop; D-1210 on P15: role S's build and scoring run on the
  laptop when they load no model, tokeniser and Python only, rule 25 holding, else rented). Checked by code read at
  87541262 (2 Dec 17:22): the build loads the B1 tokenizer alone (nat4_build.py through neg_advisor.token_counter,
  "the tokenizer alone is loaded, from the local cache, no model"; `neg_advisor.py build` and `neg_retrieval.py
  earlier` and `record` import no torch; neg_advisor's one torch import is in make_advisor_backend, the run path);
  the scoring loads the tokenizer alone for the at-allowance re-count (nat4_rows.py `at-allowance`,
  AutoTokenizer.from_pretrained local_files_only) and is otherwise Python (nat4_rows.py, nat4_budgeted_rows.py,
  nat4_smoke_go.py, tools/neg_reading_att4.py, score_neg_advisor.py, neg_quote_compose.py: no torch, no model); the
  files are small (attempt 3's results archives 45 to 77 KB a machine). So the laptop applies: the set, the build
  (nat4_build.py: `neg_retrieval.py earlier`, `neg_advisor.py build --earlier`, the budget refusal, `neg_retrieval.py
  record`) and the staging (nat4_stage.py) run in role S's laptop folders and the lead's launch folder; the smoke
  and each chunk on their own gpu_1x_a10; the smoke go (nat4_smoke_go.py), the fetch snapshot, `nat4_rows.py score`
  and `nat4_budgeted_rows.py` in role S's laptop folders, Python and the tokenizer only, with the B1 tokenizer in
  the local cache offline (a missing tokenizer stops the build at its `tokenizer` step, never a download); no role S
  machine is rented for attempt 4; the bound commit's gate on its own rented machine (sealed arm G, B12); the cloud through the
  role C intent on the laptop (API calls only, no model loaded there).
- T0 is the smoke's launch. The read time is the planned launch of the last chunk plus 5 + run + (2N + 5) + 10 + 1
  minutes (boot and upload, the run window, the items in hand, fetch, composition and scoring, margin; with run and N
  the values of the timing line above, D-1207; 211 minutes at D-1210's run 78 and N 56; the 75 minutes of D-1196's 40
  and 7 are void), written as a clock time in
  DECISIONS.md with the smoke go, before the first chunk launch and before any chunk reply exists. If the last chunk is
  launched later than planned (a refused or waiting chunk), a new read time (its actual launch plus the same minutes) is
  written before that launch, never after any chunk reply is seen. At the read time one fetch is begun; its snapshot
  digest and fetch time go to DECISIONS.md before scoring (B7 item 1). Items not finished at that snapshot count not
  answered on the read-time line and are read later on their own line (rule 13).
- Over rule 14's 20-minute target: it goes to the status table with that cause (issue #348 linked).
- Cloud: a 4-call smoke with the smoke machine, and the headline run after the smoke go, with the chunks, through the
  role C intent, 6,144 max tokens.
- Cloud runner pins, added 2 December 2026 17:45 +0300 (D-1212; the file is DRAFT): the bound tree's
  cloud_reference.check_approval accepts only "Seckin: evet" and refuses the rule-4 line, so the cloud tool runs from
  the lead branch at the merge 849e4cc23bd8a9809ba6ce47af63b0fef644de27 (fix/negatt4-stop-reasons 73e5f715, which
  brought negatt4/form's stop_reasons.json writer onto the lead branch; check 339 PASS alone there). Blobs at
  849e4cc2: benchmark/baselines/cloud_reference_b1.py 9a96fb36a0fa2ee85955dee926d148c06f16920a324692ea33ea826bc6ecd8bf
  (byte for byte the one at 87541262), its checks cloud_reference_b1_checks.py
  3281b7eb0290aca934fe7b87bd6c8a74da4ab705c232dae99f007803b9d95a80 (equal to the B12 pin),
  benchmark/baselines/cloud_reference.py 018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41 (accepts
  "Onay: kural 4, D-<n> (<time>)", 30cde59b). The prompts are still B1's texts built at 87541262 (B3 item 5). The
  runner external/s05/NEG_ATT4_CLOUD/nat4_cloud_run.py 0bcc0b4cfcb78e465d144942073e3aca5effff3aefb2c711539e6c3432933989
  (route `lead`, pinned to that commit and those two blobs; its proof test_nat4_cloud_run.py
  19edaf2a9bfac5e120dbdf83380a583bcd4bb68ecad2c3e664605f3b6b68ffa4, 15 of 15 PASS). The approval line under each
  FOR_SECKIN heading is "Onay: kural 4, D-<n> (<time>)", never "Seckin: evet" (D-1205, D-1212).

## B10. Money (rented machines: hard limit 750 USD, D-1164, D-1191; the Claude API apart, D-1130)

The rule at every launch (D-1193, replacing D-1171's one summed forecast): tools/loop_budget_guard.py's committed
figure (spend, plus the caps of every running loop machine, plus the overrun reserve) plus this machine's cap must be at
or under 750 USD, read at call time; otherwise the launch is refused and waits (B9). Each launch also stays under the
step pre-approval read at call time from config/loop_spend_limits.json (50 USD since D-1127). Unpaid steps first
(rule 4). The 750 limit is the rented-machine limit (D-1191); Claude API spend is not counted toward it.

Every rented machine attempt 4 uses (D-1210: each light_run machine at hold 114; D-1196's 60 is void for them),
gpu_1x_a10 at 1.29 USD an hour, the A100 fallback refused (B9). The guard's forecast is hold / 60 x 1.29 x 1.3 and its
cap 1.5 x forecast (lower when the 750 rule binds); a machine is stopped by the reaper at its launch plus cap / 1.29
hours less 10 minutes, about 1.95 x hold less 10 minutes.

| Machine | Role | Hold (min) | Forecast (USD) | Cap (USD) | Stopped after |
|---|---|---|---|---|---|
| smoke | 4 v2dev_1 items, every arm | 114 | 3.186 | 4.780 | 212 min |
| h01 to h10 (10 machines) | 4 headline items each, every arm | 114 each | 3.186 each, 31.86 | 4.780 each, 47.80 | 212 min |
| role S build and scoring | build, staging, smoke go, fetch, scoring: tokenizer and Python only | on the laptop (D-1210, B9) | 0 | 0 | |
| gate machine | the bound commit's gate on 87541262 (sealed arm G) | ran (D-1196 result 16:45) | billed 1.462, in the spend | | ended |
| all 11 light_run machines | | | 35.05 | 52.57 | |

Worst case (D-1207, D-1210): the guard's committed figure, read read-only at 2 Dec 17:12 +0300
(`loop_budget_guard.ledger_state(reaper_ledgers())`, `read_spend_limits()`), was 683.98 USD spend, no loop machine
running, ceiling 750 (D-1164), so 66.02 USD were left. The 11 light_run machines at their caps are 52.57 USD, leaving
13.45 USD under 750 (8.41 if the two role S machines had been rented at hold 60); under PLAN_750's rule (c), which also
keeps R 6.59 and M 1.5, the room was 57.93 and attempt 4 uses 52.57 of it. The guard's figure is read again at every
launch; every other rented launch waits until attempt 4's machines end and the guard is read again (D-1210, PLAN_750
give-way order). Kept for the record: D-1207's rule run + 2N + 5 <= hold gave hold 195, forecast 5.450 and cap 8.175 a
machine, 89.93 USD at caps for the 11, over the 66.02 left; D-1210 replaced it (B9).

The guard counts the caps of running machines, so the smoke runs apart from the chunk waves (B6 item 4; the gate
machine has ended, role S runs on the laptop); with AL1 closed first (B9) nothing else of attempt 4's size is up. If the 750
rule would refuse a chunk, cloud items are cut first; B1, QS and QSR are never cut (G-20261202-1217, lead decision of
13:30; one word for it everywhere: "cut first"), and any cut gives QS "no claim (cloud cut)" (B7 item 9). A refused
chunk waits; it is never dropped and never chosen against another after any reply exists (B9).

The Claude API (the cloud arm): its own ceiling, 160 USD with a warning at 150 (D-1130), checked from the spend store
before the cloud smoke and again before the headline cloud run, with the cloud cap of 3.5 added (forecast 2.3, from
attempt 3's measured 2.02 USD for 36 items). The spend at each launch, the guard's figures and the API total are
recorded in DECISIONS.md at launch, not in this file.

Kept for the record, not run: the first draft's S1-N lines (24 items: forecast about 30, cap about 36; 16 items:
forecast about 20.4, cap about 25) and D-1171's summed forecast (about 705 expected, about 742 at every cap, from about
667.7), which the D-1193 rule above replaces.

## B11. Limits, said beside every figure

- The quote-checked system was selected on the public benchmark test sets (D-1150); its negotiation form is new here.
- Four factors changed against attempt 3 (B2), credited together; the arms differ from attempt 3's (plain Shimmer gone).
- Part of QS's and QSR's answers are B1's by the quote rule; the took-B1 counts stand beside every Shimmer figure.
- The quote gate checks that a quote is copied and at least 5 words (or a whole source line), not that it supports
  the label.
- Only QS carries a claim verdict; QSR is an indicator, second arm; the pipeline-alone line is not a Shimmer claim.
- The bar's sides are read against v2val_1's own B1 and cloud figures (D-1174); the development figures stand beside.
- QSR's retrieval is declared-structure lookup, not search; items with empty records are counted.
- Made-up items, development or validation only; Claude family across the generator, the labellers and the cloud
  reference; alpha lines on other items; RL rests on card firm wording.
- The negotiation game's counterfactual step (issue #312) is a separate development pilot: it is off at the bound
  commit (config/neg_counterfactual.json `enabled: false`) and changes no attempt 4 figure.

## B12. Build list (code that must exist, be fixture-checked and hashed before FINAL)

Built 2 Dec 2026 on branch negatt4/form (worktree .claude/worktrees/negatt4-form): merge 3579492f (the lead branch at
d41efe81, Phase A, onto 02269d72, so the composition calls the declared rule through scripts/shimmer_system.py
c236be41... rather than a copy), items 1 to 5 and 8 in 3ce59fbd, the existing checks re-pinned in 42877560, the review
fixes in 87541262. Bound commit (D-1196, review 3 item 4): 87541262f11a53cb367f3015f8b208c9a64a3968, tree
07c08d040c7b602382b01ad131bfe5999683eaaa, on negatt4/form, run from that commit as it is (a later merge into the
lead branch does not change the bound commit). At the bound commit config/neg_advisor_counterfactual.json is absent and config/neg_counterfactual.json (issue
#312) has `enabled: false`; a launch commit where either is present and enabled refuses. Every SHA-256 below is one
digest per file, of the committed bytes at 87541262 (items 6, 7 and 10 are files under external/s05/NEG_ATT4_LIGHT,
outside git, pinned by hash). Where the build differs from the wording below, it is named under the item. Changed
since 42877560 by the review fixes: neg_quote_gate.py (5-word minimum or a whole source line, the source slots
QUOTE_SLOTS, counts by quote length), neg_advisor.py (the 24,000-token build refusal for a prompts file with a
retrieval group, the `advice_tokens` record), cloud_reference_b1.py and its checks (stop_reasons.json and an
`at_allowance` count on the negotiation run), tools/negatt4_form_checks.py.

1. benchmark/baselines/neg_advisor_prompt.json and neg_advisor.py on branch negatt4/form from 02269d72: B2 changes 1 to
   4 (checklist slot and key, `basis_quote` instruction on every entry, "not sure" in CONFLICT and STANCES and the
   instruction, allowance 6,144 for every arm, optional `cites` key, the `RETRIEVED PASSAGES` slot filled only for the
   QSR group), with the shared in-order helper. Fixture checks: a rendered prompt ends with the checklist; its ids equal
   `advice_schema`'s tuple ids in order; a config without the key is refused; the game form is byte identical; "not
   sure" validates in both schemas; non-QSR prompts carry no retrieval block. SHA-256: neg_advisor_prompt.json
   c2219de9fe7b50d3e59716ebfc5f08ca578e842a606533f76d76df8708aa7df7, neg_advisor.py
   5ca3d1e1cc6e0a0878cecb9cb0075be4545e3a8def67b40712561d52e76e81ab. As built: "not sure" is in new advice label sets
   (neg_advisor.ADVICE_CONFLICT, ADVICE_STANCES), not in CONFLICT and STANCES, because the step-wise chain's declared
   answers must map one to one onto STANCES; the advice schema and parse_advice take it (bears on R4).
2. benchmark/baselines/neg_retrieval.py (new): builds the per-proposal retrieval record of B4 from an item's declared
   structure, deterministic, ids only into the record's index; fixture checks on a synthetic item (article match,
   newest round first, 3-passage and 1,200-character caps, sentence cut, empty record). SHA-256
   fce52e0a2bd0e0f074261c7d4b67d76a0253a51a365c843a5054d8c0d4fcce32. As built: the earlier drafts are the v2 build's
   earlier_wordings (one round-before version per proposal), reaching the prompt through `neg_retrieval.py earlier
   --set` and `neg_advisor.py build --earlier` (two role S steps); the red-line sources are the advised party's
   earlier-round positions on the article for red lines whose source is earlier_rounds (bears on R5).
3. benchmark/baselines/neg_quote_gate.py (new): the per-entry quote gate of B4 (whitespace collapse and NFC only,
   `cites` check for QSR); fixture checks on pass, fail, empty quote, wrong cited passage. SHA-256
   eb156b85fe7ebcbff6c32e4bf3e756e1ca3c2defaf62b27ca65fda789b4bb33c (5-word minimum or whole line, QUOTE_SLOTS, counts by length).
4. A config group for QSR in the advisor's group declarations (system_advice with retrieval on), at the new commit;
   provenance strings as system_advice's. As built: a separate prompts config,
   benchmark/baselines/neg_advisor_prompt_qsr.json 7a0fa11e40efdb5b7d1d36ad75e627d6a8534abc6a9a3ceeba97600ca22c6910,
   the shipped config plus `retrieval: true` on system_advice alone (not a sixth group: the unchanged scorer reads the
   system arm only from system_advice); B1 prompts byte-identical under both configs.
5. benchmark/baselines/neg_quote_compose.py (new): composes QS and QSR from saved system_advice and B1 replies by the
   quote rule of B4 (reusing quote_read's rule order), writes composed rows with `from` and `quote_checked` and the
   rule's counts; fixture checks mirroring quote_read's known answers. SHA-256
   36bcbf59d8c00ba4626dad82a14e8c54b813ebdf543fab1e26c0fca50ab0e936 (the rule through scripts/shimmer_system.py, which
   holds quote_read.py to dab9b6f4).
6. The rows tool successor of nat3_rows.py (role S, external/s05/NEG_ATT4_LIGHT/nat4_rows.py): four arms, "not sure"
   read as A, at-allowance F with its own count; and the rows-to-budgeted adapter nat4_budgeted_rows.py. SHA-256:
   nat4_rows.py 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1, nat4_budgeted_rows.py
   4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88, proof test_nat4_rows.py
   57ad7304dd4ce13882d76a45f75a5372a50d2b5bf635248a6fda94331b3627fb (B7 item 1; the earlier pins 442c9678, a208afb0, 04fc6ccc, 474daae0 and 9d035ab4 are void). As built: QS and QSR are
   composed inside nat4_rows.py from role S's manifest after the system step (B5); at-allowance lists come from its
   `at-allowance` subcommand (re-tokenised as nat3_step0.allowance counts; a listed item's row reads at_allowance
   only when its reply has no readable object) and the cloud's from `cloud-at-allowance` (stop_reasons.json); nat4_budgeted_rows.py writes the
   headline and information files apart and caps the escalation batch (`cap-batch`); nat4_rows.py reads the smoke go file per arm and takes `--cloud-cut`.
7. The smoke's mechanical go tool (B6, nat4_smoke_go.py) with a go case and one failing case per check. SHA-256
   d49d6bad49355707b78dcc476476154b7c6ac17b763ce8a2f4db48b1da72cab7, test 36f02cef83ca3b8138c4e340f8db4d8b8e7aa366cd8821c7c00d7980e167a5c6.
8. The NEG-READING-A known sample extended by the "not sure" and quote-gate rows (B6 item 1 (c)). SHA-256:
   config/neg_reading_sample.json e2a63d6d35c8f58ef8513322800c476bb6d417030f9cc5afa44297643702e256, its reader
   tools/neg_reading_att4.py f981f5cee154533a00800d64b7c54aa01440aae38ceb6a5bc4a00d40ad261819 (tools/neg_reading_check.py
   unchanged, 9090998c...). The build's own checks: tools/negatt4_form_checks.py
   e746e164bf1d791446c5f7b5234cbe87d7328112cde38ffa8b3527b5c787ce0d (58 checks, 6 neutralisations, PASS).
9. Role S requests: the set (S1-V: ids to role S's record, health recount, panel-overlap count; S1-N: the draw, the
   generation and label pre-registrations), the build at the bound commit (B3 item 5), and the empty-record count.
10. Role S's build and staging tools (external/s05/NEG_ATT4_LIGHT, outside git): nat4_build.py
    d23ae1ea5f54f6cefdd342efbb018da8ec2469d058a4289875e08676aca0460d with its fixture proof test_nat4_build_kept.py
    cb3f3d464dbb275bce75cccc77f9325f53cf60a4dd62f4c811317d7fb2f1bd8c, and nat4_stage.py
    cbc0d2c9d7b12ad64817f3bf4ee7ceb8a99f652b15f056e8708e9862181de071 with test_nat4_stage.py
    d4fd93a5b88780db4ef8093455810f34d42d4300dfe75d27f13872f9a739e9e2 (both proofs PASS, commit 5f446364's note).
The existing negotiation fixture checks (tools/neg_advisor_d711_checks.py, tools/neg_structure_checks.py and the gate
checks naming neg_advisor) run green on fixtures, and the stager's unpaid fixture run at the new commit passes, before
any launch. A refusal stops attempt 4 before any spend.
Re-pinned in 42877560 (D-1154), each run singly on the laptop, PASS: tools/replay_methods_checks.py groups 515, 516,
518 (allowances 6,144; d890ccda818c102ba86f8d61c145a9e9dba0a167727d590b58038614d9e9a7ab) and 708;
tools/neg_advisor_checks.py (92 proofs; test_18i's neutraliser names the stance enum with "not sure";
177f82c03de7d14679fa10b4e7b3c1c8cec024f5fa94550a18e954cf99709d9f); benchmark/baselines/cloud_reference_b1_checks.py (58
of 58; B1's cloud turn at 6,144; at 87541262 3281b7eb0290aca934fe7b87bd6c8a74da4ab705c232dae99f007803b9d95a80, with the stop-reason checks). Unchanged and
PASS at 42877560: neg_advisor_d711, neg_advisor_round1, d715, diff_check_checks, empty_answers, neg_conflict_fix,
neg_frame, neg_improve (531 to 535), neg_optional, neg_reading_checks, neg_red_line_v2, neg_round2, neg_round2_m4m10,
neg_structure, neg_synth, neg_synth_v2_part4. The full gate (scripts/verify_session1.py) is not run on the laptop:
the bound commit's gate runs off the laptop (sealed arm G, GATE-ARM-A, on its own machine, cap at most 3 USD, B10). Pass rule
(review 3): the gate passes when its failing set equals the failing set recorded for e9cccd28 (11 reds), check id for
check; any other failing set makes the gate line read "(gate failed)" beside every attempt 4 figure, and attempt 4 does
not wait for it. It ran before FINAL (job gate-negatt4-87541262, tested commit 87541262, external/s05/GATE_NEGATT4_20261202/results/shimmer-loop-suite-gate-negatt4-20261202t123402/results/job_report.json,
SHA-256 7fed7fa1ef2deefeb911d43f4952a04b5aa76e50d6c38e03cff42cb3c6e9e4ec): 611 checks, 591 PASS, 13 FAIL, 2 ERROR,
5 SKIP; the failing set is e9cccd28's 11 reds plus 292, 339, 395 and 530, so it does not equal the recorded set. The
code gate line "code gate on 87541262: failing set is the 11 recorded reds plus 292, 339, 395, 530 (gate failed)"
therefore stands beside every attempt 4 figure and table, with no wait. It is a line of its own: it is not one of the
three per-arm gate conditions of B7 item 4 and changes no verdict word. The diagnosis of the four checks goes to
DECISIONS.md as its own line, not into this file.

## B13. Open questions for the blind Opus reviews, their outcome, and the changes after the reviews

- R1: Is the quote rule per label (conflict and stance taken apart, each by the (dN) order) right, or should a failed
  gate move the whole entry to B1's?
- R2: Under S1-V, is one validation look with four arms and a form never run before acceptable, given the smoke on
  4 v2dev_1 items is the only rehearsal?
- R3: Is 6,144 for every arm (B1 included) one factor, or should B1 keep 2,048 as the bare model's attempt 3 setting?
- R4: Does "not sure" in CONFLICT and STANCES change what M1, M4 and M10 score (their label sets) beyond A?
- R5: Is the retrieval record's article-id match enough to call QSR "retrieval" as D-1151 words it?
- R6: Rule 20 against D-871's 5 percent line: "values printed, verdict inconclusive (gate failed)" kept from the first
  draft.
- R7: nat4_rows.py scores QS and QSR as the scorer's system arm, so system_python and withhold (with the audit) run on
  the composed reply, after the quote rule; a label taken from B1 can then be withheld or overwritten by Python's
  step. Right order, or should the quote rule run on the system arm's scored reply instead?
- R8: the oddity alarm counted on non-A rows (A rows out of both the misses and the total, the A count beside it),
  with the shipped alarm recorded but deciding nothing: is that the NEG-READING-A intent, or should an arm whose rows
  are mostly "not sure" carry a gate line of its own?

Changes after the reviews (2 December 2026, about 13:30 +0300). Two blind Opus reviews: review 1, 16 gaps, 6
blocking; review 2, 16 gaps, 7 blocking. The lead's decisions on them (D-1174 and the lead's list of 13:30) are applied
as follows:
1. Bar (D-1174; review 2 gaps 1 to 3): both D-842 sides against v2val_1's B1 and cloud figures, development figures
   beside; only QS gets a claim verdict, QSR "indicator only, second arm"; a failed gate prints the verdict word with
   " (gate failed)" and one gate line, one form in this file and the code (B7 item 4, B8).
2. Order (review 1 gap 3, R7): Python's system step on the pure system_advice reply with its own audit first, withheld
   or refused entries unreadable, then the quote rule with B1, then scoring with no second step; source and agree
   shares from the scored reply (B5, B7 item 1).
3. Rules 20 and 13: compose on the items present; absent rows missing; a partial or never-run chunk never stops the
   run; the manifest is the fetch snapshot whose digest goes to DECISIONS.md before scoring, later items on their own
   line (B7 item 1). Fixture cases in test_nat4_rows.py: a never-run chunk, a partial chunk, a gate failing during a
   bar reading, a Python overwrite (N7, N8, N9).
4. Coverage (D-871) on non-A rows, the A count beside (B7 item 1, item 4).
5. Quote gate minimum: 5 words or a whole source line; the source list corrected to the four prompt slots; pass counts
   by quote length (B4).
6. F counting: M1's label set is neg_advisor.CONFLICT; at_allowance only for no readable object; the cloud's from
   stop_reason, printed apart (B7 item 1 (3)).
7. Rule 21: per-measure groups are the headline, "-all" information only; the escalation draw from the per-measure
   groups, at most 30 per arm in total (B7 item 5).
8. Retry: no call retries in any arm; resume only for calls never sent; the machine-start retry is infrastructure only
   (B9).
9. Pipeline alone: an information line from the same replies, not composed, labelled not a Shimmer claim (B4).
10. Pins: `--expect-bar-sha256` and `--expect-health-sha256` (and `--expect-manifest-sha256`); neg_retrieval.py pinned
    in nat4_rows.py; lines for the v2val_1 id digest and the bar JSON (B8; both since filled).
11. Money: 750; cloud items cut first, B1, QS and QSR never cut; the API total checked against D-1130's 160 USD (B10).
12. Run order: the smoke go written before the chunks launch; waves of 3 machines 60 s apart (rule 27); the read-time
    margin rechecked; the machine named for each role S step; a QSR prompt over 24,000 tokens refuses the build, no
    trimming (B4, B6, B9).
Outcome of R1 to R8 (review 3 item 6):
- R1 kept as written: the quote rule (dN) runs per label (conflict and stance apart).
- R2 kept as written: one validation look (D-1155), the smoke the only rehearsal; the smoke go is written first (B6).
- R3 kept as written: 6,144 for every arm, B1 included, one factor (B2 change 4).
- R4 decided: "not sure" is in the advice label sets (ADVICE_CONFLICT, ADVICE_STANCES), not in CONFLICT and STANCES;
  M1's label set stays neg_advisor.CONFLICT; a "not sure" row is A and nothing else changes (B7 item 1, B12 item 1).
- R5 kept as written, with QSR an indicator only, second arm (D-1174): its retrieval is declared-structure lookup (B11).
- R6 decided: no "inconclusive"; the verdict word carries " (gate failed)" beside its figure (D-1174 point 3, B7 item 4).
- R7 decided: Python's system step on the pure reply first, then the quote rule, then scoring with no second step (B5).
- R8 decided: the alarm and the coverage are counted on non-A rows with the A count beside; no extra gate line (B7).

Changes after blind review 3 (2 December 2026, about 15:30 +0300; one blind Opus review of this file, 8 blocking and
14 not blocking; it replaces the review 1 and review 2 texts that were lost, and closes their gaps, review 1 gap 14
and review 2 gaps 6, 13 and 14 included). The lead's decisions (D-1196 and the lead's list) are applied as follows:
1. Money (blocking 1): every machine listed with hold 60 and the formula cap; the A100 fallback refused; D-1171's sum
   replaced by D-1193's rule at every launch; a refused chunk waits, the read time rechecked, no chunk chosen after any
   reply exists; the Claude API apart under its own 160 USD ceiling, not counted toward 750 (B9, B10).
2. Timing (blocking 2): --hold-minutes 60 --run-minutes 40 --item-minutes 7 (40 + 14 + 5 = 59 <= 60; void under
   D-1207, see the D-1207 changes below); launch only
   after AL1 has closed (D-1193) (B9).
3. One digest per file everywhere, the 87541262 ones (blocking 3; B3 item 5, B12).
4. Bound commit 87541262 (tree 07c08d04) on negatt4/form, no merge; the counterfactual config absent or off (blocking
   4; B12).
5. v2val_1's floors and ceilings and the health file digest before FINAL; "before the read" dropped (blocking 5; B3
   item 1, B8).
6. Launch-time values recorded in DECISIONS.md at launch, not here; R1 to R8 marked above (blocking 6; header, B13).
7. nat4_rows.py reads the smoke go file per arm, held to its digest in DECISIONS.md (blocking 7; B6, B7; tool changed,
   test case N10 and N4).
8. Excess abstentions to docs/loop/private/ESCALATION_QUEUE.md for Seckin (rule 21); no AI panel (blocking 8; B7
   item 5).
9. Not blocking: the bar file required (B7, B8; tool changed); the read-time snapshot rule with the fetch time (B7,
   B9); the scoring request placed at the read time, no count opened before (B7); the cloud headline run after the
   smoke go (B6, B9); one word for cloud cuts, "cut first", and any cut gives QS "no claim (cloud cut)" (B7 item 9,
   B10; tool changed, N10); the quote rule named (dN) (B4); rule 11's headline name "Shimmer (quote-checked)" (B7
   item 8); nat4_build.py and nat4_stage.py pinned with their tests (B12 item 10); light_run.py's launch digest pinned
   at FINAL (B9); a panel overlap other than 0 refuses the launch (B3 item 4); the gate pass rule against e9cccd28's 11
   reds, else "(gate failed)" beside the figures with no wait (B12); BA never sets a verdict (B7 item 2); #312 named
   as a pilot that changes no attempt 4 figure (B11); "whitespace words after NFC" (B4).
After review 3, the supervisor's item (G-20261202-1615, D-1200): one declared not-sure form for every arm and QS's
abstain path stated (B7 item 10, B8).
Closed after that (2 Dec, lead's list): M1's ceiling, the pilot's label ceiling carried by the bar's own section 2.2
(B3 item 1); the bar file written and pinned, and the v2val_1 id digest from role S's floors record (B8); light_run.py
and light_remote.py pinned at 87541262 (B9; void under D-1207, re-pinned at the lead tip); the gate run on 87541262 and
its line (B12).
Filled at 17:02 (2 Dec): the v2val_1 health file digest, from role S request REQUEST_ROLE_S_V2VAL1_HEALTH (B3 item 1,
a3d06032). The FINAL mark set then is withdrawn under D-1207.
Changes under D-1207 (2 Dec 17:16 +0300; returned to DRAFT, no launch and no void, the SHA-256 never recorded):
1. Timing (B9): D-1196's 60, 40 and 7 void; the measured basis from attempt 3's staged items, the stated scaling and
   margin, and the rule run + 2N + 5 <= hold written; at the computed hold 195 the worst case at caps passes 750
   (B10), so the hold, run window and item minutes are TO_FILL by the lead's decision.
2. Money (B10): the light_run rows TO_FILL; the computation and the guard reading of 17:12 written; the gate machine's
   row shows its billed 1.462 USD.
3. Run path (B9): light_run.py fd87235d and light_remote.py 749f25de from the lead tip (blobs at 4a59437f), the guard
   reading the D-1164 limits; items and shipped code from 87541262.
4. B1 component reason (B9): "attempt 4 B1 arm, bare model (D-1196)" on every light_run launch.
5. Read time and fetch fallback (B9): written as the formula over run and N.
Filled under D-1210 (2 Dec 17:23 +0300): the light_run `--hold-minutes 114`, `--run-minutes 78`, `--item-minutes 56`
(B9), the B10 rows, the read time (211 minutes after the last chunk's launch) and the fetch fallback (201 minutes after
each launch); P15: role S's build and scoring on the laptop (B9). No TO_FILL is left in this file. FINAL at 18:11
+0300 (D-1210, D-1212, the build hand-back of 17:54; dated line in the header).