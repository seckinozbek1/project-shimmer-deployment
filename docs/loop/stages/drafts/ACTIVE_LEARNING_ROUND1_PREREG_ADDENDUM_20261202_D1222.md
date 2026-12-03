# Active-learning round 1: dated addendum to the pre-registration (D-1217, D-1222)

Written 2026-12-02 18:50 +0300 by a lead helper. DRAFT until the lead commits it as adopted in DECISIONS, which must
be before role B's revision 4 read (REQUEST_ROLE_B_AL1_SCORE_R4.md step 5). No AL1 reply, label, key or figure was
read for this text.

The pre-registration `docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md` is FINAL at commit 59779679,
SHA-256 e053fccceb7dd3a6990ee52da5259ed87791c1918cc79eb75383c50798c99825 (checked again 2 Dec 18:30). It is not
edited. This addendum records what happened after its read time and how round 1 is read under D-1217 and D-1222. Where
it and the pre-registration differ, the difference is named here as a deviation, never written into the FINAL text.

## A1. The arm deviation (D-1217 diagnosis (b))

- Declared (section 4): B1 is "the bare model with the NEWPOOLS replay prompt", passes as NEW_SEMTAB_BIG's
  passes_b1.json (3ba37325). The NEWPOOLS B1 replay prompt is J1's: `doc_judge_prompt_j1.json`, config_sha256
  477fa07a0ac84cc5c99de18d5fd6d6f8d1421fac39e14c9d0dd3f3fdbebc5361, groups judge_direct and judge_reason, both
  `unsloth/phi-4-bnb-4bit` at the base checkpoint, form b1 only, 2 prompts a statement (81 of 81 NEWPOOLS SEM-TAB
  bundles loaded phi-4).
- Run at 14:25: the staged `b1/replay_prompts.json` of the 47 tables were built by `doc_judge.py build --b1` under the
  default G1 config (`doc_judge_prompt.json`, config_sha256 3a07d01a): groups phi (Phi-3.5-mini) and qwen_tuned (the
  tuned Qwen adapter 8354d654), 864 prompts in two forms. The staging request pinned only b1_prompt_sha256 (ab607fd5),
  which is the same in both builds, so its check passed. B1 ran 47 of 47 at exit 0, as a different arm.
- The reader refused it (role B's revision 3, BLOCKED_R3, 17:37: beta_read's b1_arm accepts judge_direct and
  judge_reason only). Relabelling phi as judge_reason would score Phi-3.5-mini as the declared phi-4 arm: not done.
  The phi form-b1 prompts are byte-equal to J1's judge_reason form-b1 prompts (216 of 216 on the compared fields); the
  model is not.
- So at the read time (16:25:04) the declared B1 arm had not run. This is a deviation of the run from the
  pre-registration, recorded here; the old B1 passes are not read in any line.

## A2. The route (D-1222, route A of the two Opus reviews, supervisor G-20261202-1800 step 2)

- A new B1-only pass in the declared J1 form at e9cccd287d64a628b7b1bc546bc901fdcb00941c on the same 47 tables
  (216 statements): prompts rebuilt by role B (H17: the lead builds no test prompts) with
  `cloud_reference.build_gate_prompts` of the e9cccd28 tree through `tools/al1_b1j1_build.py` (20d32b3f, commit
  f9e23d63), which asserts config 477fa07a, groups judge_direct and judge_reason on phi-4, form b1 only, 432 prompts,
  b1_prompt_sha256 ab607fd5, and the judge_reason prompts byte-equal to the old phi form-b1 prompts; only
  `b1/replay_prompts.json` changes in the staged folder (REQUEST_ROLE_B_AL1_B1J1_BUILD.md).
- Run with `tools/loop/light_run.py run --arms B1 --component "AL1 route A B1-only J1 pass (D-1222)"`, passes_b1
  3ba37325, AL1's pin and lock, 2 A10 (24 and 23 tables dealt in turn), hold 115, run 105, item 15 each, one wave
  (at most 3 a wave): caps 9.64, expected about 4.41 (AL1_B1J1_LAUNCH_STEPS_20261202.md, `tools/al1_b1j1_launch_plan.py`).
- Money (D-1222 condition 1): launch only after attempt 4's actual spend is in the ledger and ContraDoc's cap is
  reserved, by PLAN_750 rule (a) on the guard's reading (`al1_b1j1_launch_plan.py money`). If it does not fit under
  750 with ContraDoc ended, nothing is spent and the B3 arms are reported alone with "declared B1 arm never ran; Run
  not valid", no all-F B1 line and no QS figure; Seckin gets one line with the amount and the gap.
- Not in this route: no re-run of the 10 failed tables (they fail again for the same deterministic reason, diagnosis
  (a)), no `last_ask_refusal: "withheld"` switch (D-1036), no new round.

## A3. The lines of the one read (D-1222 points 2 and 4)

| Line | B1 | 41 statements of the 10 semantic_incomplete tables | Status |
|---|---|---|---|
| R | the declared B1 absent at the read time: every B1 item F (lead decision 13: no result at the read time); QS composed by the (d) rule with B1 absent | A in both B3 arms | the read-time line, of record |
| R-F | as R | F in both B3 and both QS arms | post-hoc sensitivity, printed beside R |
| L | the new J1 pass | A, as R | later line (rule 13); never replaces R |
| L-F | the new J1 pass | F | post-hoc sensitivity, printed beside L |

- A or F (D-1222 point 2): the pre-registration's lead decision on run-failure abstentions (lines 255 to 260) says a
  B3 run failure on SEM-TAB reaches the reader as the ABSTAIN label with the reason "abstain", which the pinned scorer
  counts A, with the count labelled beside every figure. Role B's revision 3 left the 10 exit-2 runs out of the plan
  "as no run", which would have made their 41 statements F: that was a deviation from those lines. Revision 4 puts the
  runs into the plan (A); the F variant is printed beside as a post-hoc sensitivity line. The dry stage requires every
  one of the 41 to reach the reader with the reason "abstain" before the real read.
- QS with B1 absent (line R): the (d) rule of quote_read.build_quote_arm (dab9b6f4), unchanged, applied with no
  readable B1 label: Shimmer unreadable gives ABSTAIN (rule 1), Shimmer readable is kept (rule 2 needs a readable B1;
  rule 3). al1_rows counts the composed ABSTAIN A only when both parts end A, so F here (B1's part is F). This is
  written by `tools/al1_r4.py readtime` (f5c0f1cc, commit 696f5a4f), since the reader refuses a read with no B1 pass.
- Rows, scorer and pairs as pre-registered: al1_rows.py b94e0a8e, budgeted_score.py a668d50f, al1_paired.py d951d475,
  seed 20261202, 10000 draws, 23 article clusters checked in every arm before any score, the words of section 5 for D
  at BA 0.05 only. The escalation batch is taken from line R alone.
- Dated note (D-1239, 2 Dec 23:28): the dry stage (BLOCKED_R4) showed that the 10 semantic_incomplete runs do not
  reach the reader as "abstain": the pinned adapter treats a run that reached its end with exit 0 and
  semantic_complete false as not a run failure (D-066) and labels its items from the partial run. So in lines R and L
  the 41 statements count as the pinned reader labels them (before: 41 readable; after: 25 readable, 16 abstain, by
  the dry reasons lines), not A as the table above expected. The reader, adapter and scorers are unchanged and
  nothing is mapped by hand (rule 21, section 4). R-F and L-F (the 41 as F) stay beside as post-hoc sensitivity. This
  was decided after those reason counts were seen; no gold or accuracy was seen.

## A4. The k line (D-1222 point 3)

The 17:37:26 k = 1 line (role B's revision 3, before side) read no reply and produced no figure. The read of revision
4 is the first and only scoring: it logs a second k = 1 line, and no look follows, whatever the result. D-1213's "not
scored, no figure exists" is superseded on this point by D-1217 (rule 20 and the pre-registration's line 302: every arm
is owed a number, with "Run not valid" beside D). The dry stage before the read scores invented keys only; its k lines
stay in its own folder and are not looks.

## A5. Labels on every figure (D-1222 point 5)

- Every D: "Run not valid" (word 1: B3-before and B3-after each 37 of 47 tables at exit 0 with integrity passed,
  under 45), and "the 37 valid tables of each B3 arm were selected by PROCESSOR refusals, not at random"; B3-after
  minus B3-before printed beside it.
- Line R also: "declared B1 arm never ran at the read time". Line L also: "later line (rule 13), never replaces the
  read-time line". R-F and L-F: "post-hoc sensitivity (D-1222 point 2), not the line of record".
- Beside every B3 and QS figure: the reason counts of the 41 statements per side, and the count "A from the reader
  reason abstain (a run failure on SEM-TAB counts A under the pinned scorer)".

## A6. Lessons for round 2 (recorded, not applied here)

- A staging request pins the B1 prompt file's config_sha256 and groups (and the model ids they load), not only
  b1_prompt_sha256.
- The 45-of-47 gate was set without the measured base rate: 13 of 81 NEWPOOLS SEM-TAB B3 tables ended
  semantic_incomplete the same way (16 percent), which gives about a 1.3 percent chance of 45 or more of 47. A run gate
  is set from the measured failure rate, or the cause (#321 cause 1, `last_ask_refusal`) is measured first.
