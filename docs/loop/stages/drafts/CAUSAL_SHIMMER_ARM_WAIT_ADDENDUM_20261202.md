# Causal probe: the Shimmer arm waits for the new Shimmer (D-1245), addendum draft

Status: FINAL 2026-12-02 23:50 +0300 (D-1247), written by a lead helper; two Opus checks (both APPROVE WITH FIXES, all 16 fixes applied); in force by reference from both causal preregs. D-1245
asks for two Opus checks of the addendum before it is appended. No causal item, reply or figure has been read by
anyone; no local causal call has been made; the cloud arm has not run. Sources read: DECISIONS D-1235 to D-1245 and D-1249,
`docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md` (with section (i)), `docs/loop/stages/CAUSAL_LOCAL_ARMS_PREREG_20261202.md`
(DRAFT, with the D-1240 amendment), `docs/loop/stages/CAUSAL_PROBE_PLAN.md`, `docs/loop/stages/drafts/REQUEST_ROLE_R_CAUSAL_CLOUD.md`,
and FACTORS-A in `docs/CLAUDE_REFERENCE.md` (line 1582).

## 1. The arms, and which run Shimmer code

Four arms exist, all on the same 294 questions (CLadder 144 of 432, Corr2Cause 150 of 250 after D-1240). Three are
local (local arms prereg section 4, lines 53 to 58), one is the cloud reference (beta prereg (d), role R).

| Arm | Name in every table | Model call of its own | Runs Shimmer system code | Goes now or waits |
|---|---|---|---|---|
| B1 | bare model (B1) | yes: the B1 prompt form (`b1_prompt.json`, rendered as `bare_model.py` renders it), 294 calls | no (only the light path's replay harness carries the call; no engine, no gate, no composition) | goes now |
| E | engine alone | yes: the fields prompt (`causal_probe_prompt.json` `fields`), 294 calls; the answer is computed by `scripts/causal_engine.py` from the filled fields (`causal_probe.py judge`) | yes (the plan's "Shimmer way", plan section 4.2) | waits |
| QS | quote-checked Shimmer, from now "new Shimmer" (the headline arm) | no: composed in Python from E and B1 by `scripts/shimmer_system.py` `compose_rows` over `quote_read.build_quote_arm`, with the causal quote check of `benchmark/baselines/causal_quote_gate.py` | yes | waits (it needs E; it also reads B1's labels) |
| cloud | cloud reference (stored) | yes: role R, the B1-form prompt only (the fields prompt is filtered out of the subset file, beta prereg (h) line 198), `causal_probe_cloud.py` at 7b3f0357 | no | goes now |

What "the Shimmer arm" is, for D-1245: E and QS together. E is the only local arm whose model call is Shimmer's own
prompt, and QS has no call of its own. B1 and the cloud arm touch no Shimmer system file.

Two facts that shape the addendum:

- QS takes B1's label whenever E is unreadable or E and B1 disagree and the quote check does not pass (local prereg
  lines 64 and 65, 72 and 73). So the B1 replies that go now are an input of the Shimmer arm that comes later.
- The plan and the local prereg put B1 and E in one replay pass on one model load (plan lines 184, 375 and 376,
  455 and 456; local prereg lines 18, 30 to 32, 185 and 186). D-1245 splits that pass in two.

## 2. Addendum text

### 2a. For the local arms prereg (`CAUSAL_LOCAL_ARMS_PREREG_20261202.md`), appended as a dated section

```
## Amendment of 2 December 2026 (D-1245, D-1247): the Shimmer arm waits for the new Shimmer

Written 2026-12-02 before any causal item, reply or figure was read and before any local causal call. Seckin's
decision D-1245 (23:33, G-20261202-2335): the bare arm and the cloud arm go on as planned; the Shimmer arm waits
until the fix from the supervisor's two Fable logic reviews of attempt 3's dev36 outputs (G-20261202-2333) is coded
as a new Shimmer and passes an unpaid check; the Shimmer arm then runs with the new Shimmer, labelled by its commit
(D-1243). Where this section and sections 2 to 8 above, or the plan, differ, this section wins.

1. Which arm waits. The Shimmer arm is E and QS (section 4). E's 294 fields-prompt calls and every QS label wait.
   B1's 294 calls go now in a pass of their own (the B1 pass). The cloud reference arm is role R's and is not
   changed by this section.

2. The trigger. The Shimmer pass is launched only after a DECISIONS entry with its own decision id records all of:
   (a) the fix coded on the lead branch as the new Shimmer, at a named commit; (b) its unpaid check passed as D-1249
   defines it: the fix's own fixture tests pass, the unpaid replay counts on attempt 3's saved answers are recorded
   per pattern (counts only, no score), and two Opus approve both the replay counts and the merge (D-1249), each by
   its own output, not by a reading of it; (c) the new frozen commit for this probe (point 3) with its re-pinned
   rows. No other event starts it, and no causal reply or figure is an input to the fix or to the trigger.
   Rule 20 fallback: if by 2026-12-09 23:59 +0300 the fix has not passed (b), or the further addendum of point 3
   (quote_read.py or causal_quote_gate.py changed) has not been appended with its two Opus checks, the Shimmer pass
   runs on the quote-checked Shimmer commit already named: the B1 pass commit, the last bound commit before any fix
   merge, labelled "quote-checked Shimmer <B1 pass commit>" (D-1243 version label); its section 9 rows and section
   4 pins are those of the B1 pass, unchanged. The fallback decides only when B1, E and QS are scored: role C
   scores them once after that Shimmer pass, so no local arm is left "not scored" for waiting. The cloud arm goes
   on as planned and is not tied to the fallback. The decision that launches it records the fallback and its date.

3. Commit binding. Two commits are named, each at its own launch and never changed after:
   - the B1 pass commit (the slot "Commit: TO_FILL" of section 2, for the B1 pass only), with its pin and install
     lock;
   - the new Shimmer commit: a new frozen commit carrying the fix, tagged by the lead, a descendant of the B1 pass
     commit, with the light path's pin and install lock for that commit. At that commit the plan's section 9 table
     (35 rows) and the pins of section 4 (quote_read.py dab9b6f4, causal_quote_gate.py d60de2f8, budgeted_score.py
     a668d50f, the adapters, causal_engine.py, causal_probe_prompt.json) are re-hashed; every row that changed is
     re-pinned in a dated note of the plan's section 9 with the commit and the reason (as D-1192 did for
     scripts/pipeline.py), and every row that did not change is listed as unchanged. Role C's frozen-digest check
     (plan lines 504 to 506) is run against the re-pinned table. The commit record also lists, by Python diff of
     the two commits, which files on the E and QS path changed; if none did, it says so ("the fix does not touch
     the causal path") and the arm is still labelled by the new commit.
   - If quote_read.py (dab9b6f4) or causal_quote_gate.py (d60de2f8) changes at the new commit, the Shimmer pass
     does not run under this section: it waits for a further dated addendum, written before any causal reply or
     figure is read and with its own two Opus checks, that restates the composition rule and the quote check for
     the changed files. Re-pinning alone does not admit those two files. The rule 20 fallback date of point 2
     (2026-12-09 23:59 +0300) applies to that addendum too.
   - If the fix changes causal_probe_prompt.json, causal_engine.py, the adapters or causal_probe.py's build, role B
     rebuilds the fields prompts for the same 294 ids from the same draw (no new draw, no item read by the lead)
     and the new prompts file SHA-256 is recorded before the Shimmer pass; the B1 prompts and their digests stay.

4. Version labels (D-1243). Every table row carries the version column: B1 "bare model (B1), <B1 pass commit>";
   E "engine alone, new Shimmer <commit>"; QS "new Shimmer <commit>" (the name "quote-checked Shimmer" in section 4
   reads "new Shimmer" in every table); cloud "cloud reference (stored), <resolved model id>, no Shimmer version".
   Under the rule 20 fallback of point 2, E reads "engine alone, quote-checked Shimmer <commit>" and QS
   "quote-checked Shimmer <commit>". Only one Shimmer version is ever run on these items (the new Shimmer, or the
   fallback commit, never both), and none under plain Shimmer, so no causal figure is compared across versions. A causal figure of the new Shimmer is not set beside a figure of
   another set taken with another version.

5. Is the primary pairing still valid. Yes, on these conditions, checked in Python before role C scores:
   - Same items: the B1 pass and the Shimmer pass hold the same 294 question ids (checked as equal id sets).
   - Same prompt forms: B1's prompts file digest is the one recorded before the B1 pass; QS reads exactly the B1
     replies of that pass (the B1 inside QS and the comparator B1 are the same replies, by digest), so QS against
     B1 compares the arm with its own fallback, as registered. By digest means: role C records the SHA-256 of the
     B1 pass's replies file before the Shimmer pass; QS's composition step refuses unless the file it reads has
     that SHA-256, and role C checks this at scoring.
   - Same model and setting: the two passes' factor records (tools/factor_record.py, FACTORS-A) must show the same
     resolved model id, checkpoint digest, decoding policy, output allowance (2,048) and machine type (A10), and
     the two passes' light path pin and install lock must be the same files by SHA-256; and no file on B1's path
     may have changed (by the point 3 diff of the two commits).
     If any of these differs (a different install lock, or any file on B1's path changed, included), the early B1 replies are not used by QS or the primary: B1 is run again, the same
     prompts, inside the Shimmer pass on the new commit (one pass on one model load, as sections 2 and 6
     planned), the primary and QS use that B1, and the early B1 pass is reported on its own line with its commit,
     never compared with anything. The differing factor (the lock or the changed B1-path file included) is named
     in the joint row. Cost and
     cap of that case: section 7's single step, 5.00 USD.
   - What still differs, recorded and named: the code commit (the code factor), the time and machine instance
     (same type), and the model load (two loads instead of one). FACTORS-A: a figure's difference is attributed
     to one factor only when it alone differs; here the arms already differ in prompt and computation (section 4,
     the factor record line), so the commit joins that row. Every QS against B1 and E against B1 difference is
     reported as JOINT, with the factor record's list of differing factors printed beside it, never attributed to
     Python, to the fix or to the commit alone. tools/factor_record.py records no time or model-load factor, so a
     fixed note line is printed beside every JOINT figure: "B1 pass <start to end time +0300>, Shimmer pass <start
     to end time +0300>; the model was loaded twice, once per pass" (or "once, B1 run again inside the Shimmer
     pass" in point 5's re-run case). Cross-machine-type pairs are refused (both passes on the A10).

6. Read once, scored once. Role C scores the local arms once, after both passes are in. The B1 pass's replies go
   to role C unread and stay unscored until the Shimmer pass is in; no B1 figure exists before the new Shimmer
   commit is frozen. Role C's scoring of the cloud column and the lead's reading of its summary stay exactly as the
   beta prereg says (D-1245: the cloud arm goes on as planned); no local causal figure exists before the Shimmer
   pass is in, and no causal reply or figure is an input to the fix (point 2). Wherever this section says no
   figure is read before the new commit is named, it covers the local arms (B1, E, QS) only; the cloud summary is
   read as planned (D-1245).

7. Machines, time and cost (replacing sections 6 and 7 for this case). Two passes, each on two A10 machines, 65 s
   apart, questions dealt in turn in file order:
   - B1 pass: 294 calls, about 147 a machine, 1,764 to 2,205 s of calls plus about 490 s setup, about 38 to 45
     minutes remote, about 45 to 55 minutes billed a machine; forecast about 1.9 to 2.4 USD, guard about 2.5 to
     3.1 USD; cap 5.00 USD.
   - Shimmer pass: the same for the 294 fields calls, forecast about 1.9 to 2.4 USD; cap 5.00 USD. With B1 re-run
     inside it (point 5): 588 calls, section 7's figures, cap 5.00 USD.
   - Together: two passes at about 1.9 to 2.4 USD each, about 3.8 to 4.8 USD.
   - Each pass has its own T0 and read time (T0 plus 120 minutes), its own forecast line in DECISIONS before its
     launch, and its own start file. The step forecast rises by about one setup per machine (about 0.4 to 0.6 USD)
     against one combined pass.
   - Each pass uses 2 rented A10 machines and launches only while the total of running loop machines stays at 4
     or fewer with its own two included (D-1232, enforced in tools/loop_budget_guard.py), within the 750 USD hard
     limit.
   - Under QUOTE-CHECKED-A both passes are one-arm light runs with --component: the B1 pass "causal bare arm B1
     ahead of the Shimmer arm, D-1245; the system arm is the causal engine, see section 4"; the Shimmer pass the
     same with "causal Shimmer arm E, new Shimmer <commit>, D-1245" (or two arms when B1 runs again).

8. Build list addition. The staging tool of section 10 item 2 stages one prompt form per pass (B1 only for the B1
   pass, fields only for the Shimmer pass, both when B1 runs again), held to role B's digests, with a fixture
   proof for each form (neutralised fail, restored pass).

9. What does not change: the question, the 294 ids, the draws, the prompt forms (unless point 3's rebuild applies
   to the fields form), the composition rule and the quote check (unless quote_read.py or causal_quote_gate.py
   changes at the new commit: then the Shimmer pass waits for the further addendum of point 3), the scoring rules
   and outcome words of section 5, rules 20 and 21, the A10, who scores.
```

### 2b. For the beta prereg (`CAUSAL_PROBE_BETA_PREREG_20261130.md`), a short pointer section

The beta prereg registers the cloud column only, and nothing in it changes. A pointer keeps the two files aligned:

```
## (j) Note of 2 December 2026 (D-1245, D-1247): the cloud arm is not affected

Written before any reply or figure. The cloud reference column goes on as registered in (a) to (i), with role R's
request as re-bound under D-1224; it runs no Shimmer code and gets no Shimmer version (D-1243: its rows carry the
resolved model id and "no Shimmer version"). The local arms' Shimmer arm waits for the new Shimmer (local arms
prereg, amendment D-1245). This column is unaffected: role C scores it once, as (c) says, and the lead reads
its summary as (g) says. (d) holds: the column enters no comparison.
```

### 2c. The plan (`CAUSAL_PROBE_PLAN.md`)

No addendum: the local arms prereg wins on arms, machines and cost (its lines 10 to 12), so 2a covers the plan's
one-pass wording. The only plan change is the dated re-pin note of section 9 at the new Shimmer commit (2a point 3),
written at that time.

### 2d. The role R cloud request draft

Unchanged. It is cloud-only, bound to 7b3f0357, and carries no Shimmer code; D-1245 lets it go as planned.

## 3. Conflicts with the preregs and the plan (line numbers in the files as read at 23:37)

Local arms prereg (`CAUSAL_LOCAL_ARMS_PREREG_20261202.md`, DRAFT):

| Lines | Text | Conflict and resolution |
|---|---|---|
| 17 | the question says "quote-checked Shimmer" | now labelled by version per D-1243: "new Shimmer <commit>", or "quote-checked Shimmer <commit>" under the rule 20 fallback (2a points 2, 4) |
| 17 to 19 | "with the same model, load, decoding policy and allowance" | the two arms no longer share a model load; 2a point 5 prints the fixed note line (two passes' times, model loaded twice) beside every JOINT figure |
| 27 to 29 | one model and one checkpoint for both arms, resolved at run time | resolved twice, once per pass; the two resolutions must match, else B1 runs again inside the Shimmer pass (2a point 5) |
| 30 to 32 | "one B1 replay pass per machine holding both prompt forms (B1 form and fields form) on one model load" | two passes, one form each (2a points 1, 7) |
| 32 to 33 | one-arm light run with --component, one reason | two component runs, two reasons (2a point 7) |
| 34 to 35 | one commit slot | two commits (2a point 3) |
| 46 to 48 | one local prompts files digest, both forms | if point 3 rebuilds the fields prompts, the fields digest changes and the new SHA-256 is recorded before the Shimmer pass; the B1 prompts digest stays (2a point 3) |
| 57 | QS named "quote-checked Shimmer" | named "new Shimmer <commit>" (2a point 4, D-1243) |
| 58 | the cloud column is used "if read by the read time" | there are two read times; the cloud column is used if read by the Shimmer pass's read time, the later one (2a point 7) |
| 62 to 63, 76 | quote_read.py held to dab9b6f4, causal_quote_gate.py to d60de2f8 | re-hashed at the new commit; if either changed, the Shimmer pass waits for a further dated addendum with its own two Opus checks restating the composition rule (2a points 3, 9) |
| 91 to 92 | factor record: prompt and computation | commit, time and load added to the joint row (2a point 5) |
| 96, 175 to 177 | role C scores once | kept: once, after both passes (2a point 6) |
| 134 | budgeted_score.py held to a668d50f | re-hashed at the new commit and re-pinned by the dated note if changed (2a point 3) |
| 147 to 150 | 294 calls a machine on two machines | two passes of about 147 a machine (2a point 7) |
| 151 to 153 | one T0 and one read time, never moved | one T0 and read time per pass (2a point 7) |
| 154 | one start file | two start files |
| 158 to 160 | one step, cap 5.00, forecast 3.2 to 3.9 | two steps, cap 5.00 each, 1.9 to 2.4 USD each, about 3.8 to 4.8 USD together (2a point 7) |
| 168 to 173 | one launch after FINAL | B1 launch after FINAL; Shimmer launch after the D-1245 trigger decision (2a point 2) |
| 185 to 186 | the staged folder holds the B1 prompt and the fields prompt for one replay pass | one form per pass (2a point 8) |
| 197 | D-1240 amendment: "the costs are unchanged" | the split changes them: two steps, cap 5.00 USD each, 1.9 to 2.4 USD each, about 3.8 to 4.8 USD together (2a point 7) |

The prereg is still DRAFT with TO_FILL slots and two blind Opus reviews pending (lines 1, 7 and 8): the addendum
should be appended before FINAL, and the two Opus checks of D-1245 can be the same pair if the lead so names them.

Plan (`CAUSAL_PROBE_PLAN.md`):

| Lines | Text | Conflict and resolution |
|---|---|---|
| 184 | B1 "runs inside the probe's replay pass beside the fields arm, on the same model load" | overridden for this run by 2a (the local prereg wins, its lines 10 to 12) |
| 225 to 229 | factor record: items, model, checkpoint, decoding, allowance, path and hardware type the same | commit, time and load now differ; recorded, joint (2a point 5) |
| 375 to 377 | one replay pass holding both local arms on one model load | as 184 |
| 455 to 456, 465 to 467 | 1b saving: both arms in one bundle and one load | the saving is lost for this run, about one setup per machine (2a point 7) |
| 494 to 499 | one launch, then role C | two launches, role C after both |
| 504 to 506, 515 to 551 | role C refuses unless every section 9 digest holds at the frozen tag | the table is re-pinned at the new Shimmer commit by a dated note (2a point 3); the rows on B1's path must be unchanged or B1 runs again (2a point 5) |
| 13 (section 0) | never tuned or calibrated on these items | holds: the fix comes from negotiation dev36 and attempt 3's saved answers, no causal reply or figure is an input to it (2a point 2), and no local causal figure exists before the Shimmer pass is in (2a point 6) |

Beta prereg (`CAUSAL_PROBE_BETA_PREREG_20261130.md`): no conflict. Lines 93 to 96 ("if the local arms are run
later, it is a separate decision, on the same drawn items") and 74 ("scored by role C, once") hold. Line 83 ("no
Shimmer or B1 figure of Shimmer's own exists") stays true until both passes are scored. Line 174 ("The lead
reads only counts, digests and role C's summary") holds unchanged: the cloud arm goes on exactly as planned
(D-1245), the lead reads role C's cloud summary when it comes, with no added delay, and pointer (j) only states
that the cloud arm is unaffected.

Role R draft: no conflict.

Two points for the lead, not settled by this draft:

- The fix (G-20261202-2333) is about negotiation quotes, parties and stances. It may change no file on the causal
  path; then the new Shimmer's E and QS code equals the old, and the wait buys only the commit label. D-1245 is
  followed as written here; whether E's model calls could go now (E's answer is Python's, computed by `judge` from
  saved replies, plan line 455, so a fixed engine could be applied later at no cost) is Seckin's choice, not the
  lead's, since it would read D-1245 (3) narrowly. Not proposed in the addendum.
- If the B1 pass and the Shimmer pass end up on different resolved models or checkpoints, the B1 re-run of 2a
  point 5 costs one more B1 pass (about 1.9 to 2.4 USD). That is inside the step pre-approval (D-1127).

## 4. DECISIONS line (D-1247)

```
- 2026-12-02 HH:MM +0300 D-1247 (causal, D-1245 point 3; addendum drafted by a lead helper, two Opus checks before appending): in the causal probe the Shimmer arm is E (the engine's fields prompt, 294 calls, scripts/causal_engine.py) and QS (the composition of E and B1 by scripts/shimmer_system.py compose_rows over quote_read.build_quote_arm with causal_quote_gate.py); B1 (bare model, b1_prompt.json) and the cloud reference (role R, B1 form only, 7b3f0357) run no Shimmer system code and go now. The local arms prereg gains the dated amendment 'the Shimmer arm waits for the new Shimmer' (text: docs/loop/stages/drafts/CAUSAL_SHIMMER_ARM_WAIT_ADDENDUM_20261202.md section 2a) and the beta prereg the pointer (j) (section 2b), both written before any causal item, reply or figure was read: B1 runs now in its own pass (2 A10, cap 5.00 USD, forecast 1.9 to 2.4 USD, its own T0 and read time, --component); the Shimmer pass the same, about 3.8 to 4.8 USD together; each pass launches only while 4 or fewer loop machines run with its own two included (D-1232), within the 750 USD hard limit; the Shimmer pass launches only after a decision records the fix coded at a named commit, its unpaid check passed as D-1249 defines it (fixture tests pass, replay counts on attempt 3's saved answers recorded per pattern, two Opus approve both the replay counts and the merge), and the new frozen commit with the plan's section 9 rows and the section 4 pins re-hashed and changed rows re-pinned; if quote_read.py or causal_quote_gate.py changes at that commit, the Shimmer pass waits for a further dated addendum with its own two Opus checks restating the composition rule; rule 20 fallback: if by 2026-12-09 23:59 +0300 the fix has not passed its unpaid check or that further addendum is not appended, the Shimmer pass runs on the B1 pass commit (the last bound commit before any fix merge), labelled 'quote-checked Shimmer <B1 pass commit>', and B1, E and QS are scored after it, no local arm left unscored for waiting; the cloud arm is not tied to the fallback; QS reads the B1 pass's own replies (same 294 ids, same B1 prompts by digest; role C records the replies file SHA-256 before the Shimmer pass, the composition step refuses any other file, role C checks it at scoring), and if the two passes' factor records differ in resolved model, checkpoint, decoding, allowance or machine type, or their light path pin or install lock differ, or any file on B1's path changed by the commit diff, B1 runs again inside the Shimmer pass, the differing factor is named in the joint row and the early B1 is reported on its own line; the commit is a recorded factor and every QS or E against B1 difference stays JOINT (FACTORS-A), with a fixed note line beside each JOINT figure naming the two passes' times and that the model was loaded twice (factor_record.py records neither); version labels per D-1243 (B1 by its pass commit, E and QS 'new Shimmer <commit>' or, under the fallback, 'quote-checked Shimmer <commit>', cloud by model id), only one Shimmer version is run on these items so none is compared across versions; role C scores the local arms once after both passes; the cloud arm, its scoring and the lead's reading of its summary go on exactly as planned, and 'no figure read before the new commit is named' covers the local arms (B1, E, QS) only. Conflicts recorded include local prereg lines 17, 27 to 29, 46 to 48, 58, 134 and 197 and beta prereg line 174. Plan: no addendum (the local prereg wins on arms, machines and cost); role R's request unchanged.
```
