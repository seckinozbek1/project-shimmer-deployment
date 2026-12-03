# Negotiation development reading, attempt 4: plan (draft, not a pre-registration)

Written 2 December 2026, 11:34 +0300, by a planner for the lead. Plan only: nothing changed, launched or spent.
Sources: RULES_20261201.md, DECISIONS.md D-1120 to D-1141, the attempt 2 and 3 pre-registrations, code (the scorer,
reread_replies.py, answer_form.py, neg_advisor.py, its prompt config, nat2_smoke_cov.py, light_run.py) and the attempt 3
light-run status files (stage seconds and file times only). No reply, label, key, score or role folder was read.

Precondition (surfaced, not assumed): attempt 3 inherits Annex A section 8 item 5, so an attempt 4 needs the operator's
own order and a new pre-registration before any attempt 4 reply. The lead cites that order's id in the pre-registration;
if none exists, one Bilgi line says so, the paid steps wait for it and every unpaid step below goes on (rule 3).

## 1. What no_piece is, its cause classes, and the unpaid checks

In `score_neg_advisor.open_point_prediction` a row is no_piece when the reply's object was read but holds no entry for
that proposal id (or only a Python-written one). A reply with no readable object is no_reply, not no_piece.
One structural fact decides most of it: the Shimmer group decodes under `advice_schema`, a tuple with one entry per
proposal id in order, so Shimmer cannot omit an entry; B1 and the cloud write a free list ("a list of any length let the
model stop after a few", neg_advisor.py near line 2141). B1's no_piece is therefore the bare model's own behaviour, not
a run fault. Counts on record: attempt 1 B1 67 of 139; attempt 2 smoke 16 of 25; attempt 3 smoke, with the added
sentence, 2 of 20; Shimmer 0 in attempts 2 and 3; no reply at its allowance in attempts 1 and 2.

| Class | Mechanism (code) | Count that shows it |
|---|---|---|
| C1 omission | free list ends early, fewer entries than ids | entries read below ids asked, no drop counted, reply far under 2,048 |
| C2 id not read | `proposals.id` not matched by `answer_form.match`, or a second entry for one id | drops `proposals.id` not_declared, ambiguous, empty, list_not_one, duplicate |
| C3 shape | entries that are no objects, or `proposals` written as one object keyed by id | drops `proposals` not_an_object, or `proposals.id` empty |
| C4 several objects | `last_object` reads the last top-level object, not the full one | note `several_objects_last_read` under `reply` |
| C5 cut at allowance | reply reaches 2,048 and the repaired object lacks its tail | replies at allowance above 0 |
| C6 key against prompt | a key proposal id not shown in the excerpt | ids in key not in prompt; ruled out on both smokes by Shimmer answering the same rows |

Attempt 2's drop line (only `alignment.basis` not_declared 4) leaves C1 as the cause there. Attempt 3's 2 rows are open.
Unpaid check, role S, counts only, by the existing tools (`reread_replies.advice` drops, `nat3_step0.py` allowance
count), on B1 and cloud smoke replies of attempts 2 and 3 and attempt 1's replies (never scored, as step 0 did):
per arm (a) replies, ids asked, entries read; (b) replies missing at least one id, and how many items hold the missing
rows; (c) missing ids at the end of the order against inside it (positions only); (d) drops by field and reason and the
several-objects note; (e) replies at allowance and the largest token count. Attempt 3's chunk replies stay unread (A4 iv).
Reading: (b) to (e) all zero but entries below ids is C1; any `proposals` drop is C2 or C3; a note is C4.
C2 to C4 are reading faults and get a reading fix under ANSWER-FORM-A (checked on a known sample first); C1 is not.

## 2. The change, equal on every arm

Recommended, for C1: an explicit id checklist in the advice template, filled by Python at build time, placed as the last
lines of the prompt: `THE PROPOSAL IDS (N): id1, id2, ...` and one sentence, `Your "proposals" list must hold exactly
these N ids, in this order.` Precedent: D-617 (the validate form listed its ids for the same reason). It needs one new
template field in neg_advisor_prompt.json and its fill in the builder, on a branch from 02269d72 (bound code: new
commit, new prompts digest, fixture run of the stager before any launch).
- Equal: b1 and system_advice share the template and the cloud reads B1's texts byte for byte, so every arm gets the
  same added lines. Allowances, decoding, models, scorer and set stay attempt 3's (FACTORS-A: one factor moves).
- Not tuned on scores: chosen from omission counts and a code read; one wording, no variants compared; tried on no item
  before the pre-registration; no reply, label or score of attempts 1 to 3 seen.
- Not taken: binding B1 to the tuple schema (it would stop being the bare model, and the cloud cannot be bound the same
  way, so arms would differ); a second call for missing ids (changes B1's one call an item, new bound runtime code).
- If the role S count shows C2 to C4 instead, the change is the reading fix alone and the prompt stays attempt 3's.
- Honest limit: this lowers B1's omissions, it cannot bring them to zero. Section 3 is what makes a reading certain.

## 3. The go line: recommendation

The 5 percent line on a 20-row smoke is too coarse to carry a go: one row is 5 percent, so two rows of one item end the
attempt. An arm whose true miss rate is 3 percent (it would pass on 36 items) fails a 20-row smoke about 12 times in
100, at 5 percent about 26 in 100, before counting that rows of one item miss together. And A4 (iv) then leaves every
paid chunk reply unread for good, which is against the sense of rule 13 (unfinished work is read later on its own line,
not dropped) and of rule 6. Recommended, written before any attempt 4 reply:

1. Smoke go per arm is mechanical only: provenance checks (b) to (d) of A5 exact; every smoke item has a reply record
   whose object reads (no_reply 0); the NEG-READING-A known sample passes; the oddity alarm (more than half not answered
   for a reading reason) is silent. The smoke's coverage share is printed and recorded, never a gate.
2. Coverage is judged once, at the full read, on all rows of the 36 items. Frozen line, unchanged: D-871 at 5 percent;
   an arm above it has "no score" there and G and bar_S stay "inconclusive". No bar rule is weakened.
3. All-rows line, always produced for every arm: each not answered row counted wrong (M10 already reads a miss as
   no_answer; the D-950 form for M1 and M4), with Shimmer minus B1 and Shimmer minus cloud, paired BCa. This is the
   rule 2 reading on development items, worded as an indicator, never as a bar met.
4. Beside it, information only: the same differences on rows both arms answered (n of N), because part of Shimmer's
   lead on the all-rows line is coverage its schema gives by construction. That sentence stands beside every figure.
5. A4 (iv) is not carried: no arm's chunk replies are left unread because of a smoke count.
6. Limits to state: the go rule was changed after two B1 no-gos on these items, from counts only; the 36 items are used
   a fourth time; attempt 3's replies are never read or scored. Two blind Opus reviews; on a split the safe option is
   point 2 alone with point 3 as a named second line.

## 4. Chunk sizing and read time

Finding from the attempt 3 status files: the machines were not slow. Run stage 803 s (smoke, 4 items), 1,042 and
1,359 s (5 items), 1,721 and 2,096 s (6 items); weights about 215 s, environment about 95 s, activation about 195 s.
Machine side from launch: 23 minutes for the smoke, 28 to 44 for the chunks, inside A7's 43-minute forecast but for one
minute. Results were written 23:42 to 00:08; all five controllers unpacked them within 16 seconds of 00:50:05. The 88 to
92 minutes is the laptop not seeing DONE for 42 to 68 minutes (the logs show no stage line after "run"; no sleep event
in the System log). So issue #348's cause is the follow step, and each machine was billed about twice its work.
- Unpaid first: find why the DONE poll returned nothing (seven controllers at once, ssh polls timing out), on fixtures
  and the WSL rehearsal. Fallback whatever the cause: a scheduled `light_run.py fetch` (D-1132) per run at launch plus
  40 minutes, and `--run-minutes 40 --hold-minutes 60`.
- Sizing: 9 machines of 4 items (the smoke is positions 9 to 12 of the hash order, new against attempts 2 and 3; 8
  chunks of 4 from the other 32), all launched together 65 s apart, one retry for a refused start. Measured 200 to 349 s
  an item gives a run stage of at most 23 minutes, 33 from launch, 42 with the launch wave.
- Read time: T0 plus 75 minutes, clock time written with the file's SHA-256 before the first launch, never moved:
  42 machine side, the fetch fallback at 40 after the last launch (about 50), scoring 5, margin 20. Later items go on
  the "after the read time" line (rule 13). Over rule 14's 20 minutes: about 9 minutes fixed a machine and up to 6 an
  item; it goes to the status table with that cause.

## 5. Money

Left: about 38.6 USD (41 under the 700 limit at D-1137, less about 2.4 since); 10 held back as D-1137. Rented: 9 A10 at about 33 to 45 minutes, 1.29 USD an hour: forecast 6.4 USD, cap 11.6 (hold 60 minutes each).
Cloud reference: 36 calls, attempt 3 measured 2.02 USD: forecast 2.0, cap 3.00. Total 8.4 USD, cap 14.6 USD, unpaid steps first.

## 6. Steps, owner, rule 14 target

| # | Step | Who | Target |
|---|---|---|---|
| 1 | Issue for attempt 4 (links #348); operator order id found or the Bilgi line | lead | 5 min |
| 2 | Form counts of section 1 (request file, counts-only hand-back) | role S | 10 min |
| 3 | Follow fault of section 4 found on fixtures; fetch fallback start file | lead | 10 min; a code fix is a one-off above it |
| 4 | Template field, builder fill, mechanical smoke tool and all-rows line in the scorer wrapper, each fixture-checked; or the reading fix if step 2 says C2 to C4 | lead (Fable plans, one helper writes) | prompts and package 5 min once built; the build itself is a one-off, logged |
| 5 | Pre-registration from sections 2 to 5, two blind Opus reviews, SHA-256 and read time in DECISIONS | lead | 10 min |
| 6 | Prompts build at the new commit, digests and token check handed back | role S | 5 min |
| 7 | Stage, unpaid fixture run of the stager, lock | lead | 5 min |
| 8 | 9 machines and the cloud run together | lead; cloud through the role C intent | arms 20 (forecast 42, cause above); cloud 10 |
| 9 | Mechanical smoke go written to DECISIONS; script scoring per finished item into one file; table in one command at the read time | role S | 5 min |
| 10 | Beta table row beside the alpha line from role S's table (rules 12 and 19), figures and counts only | role B | 5 min |
| 11 | Result and lesson to the issue, panel, FOR_SECKIN Bilgi | lead | 5 min |

Steps 2 and 3 start at once and in parallel; 4 waits for 2; 5 for 3 and 4; 8 for 5 to 7.
