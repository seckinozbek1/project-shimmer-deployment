# Root cause of empty, unreadable and incomplete replies (3 December 2026, G-20261203-1700, D-1319)

Counts only. No reply text, answer key or benchmark/keys file was opened. Sources: the two dev36 scoring hand-backs (SCORE, SCORE_R2), CCAUSAL_SCORE.json, CCAUSAL_READABLE_COUNTS.json, CAUSE1_DONE.md and CAUSE2_DONE.md (readers unblinded by map1 and map2 as D-1305 recorded), DECISIONS D-1302 to D-1319, and the live interim counts the coordinator relayed from the running causal fix1 machine. Each section keeps "COUNTED" (what the files show) apart from "INFERRED" (what I conclude, and what would settle it).

## 1. Root cause in plain words

1. The engine arm (E) fails because the model is asked to fill a contract of fields (a closed-world flag `complete: true`, required keys, a choice between the graph form and the independence form) and does not follow it. The engine then refuses, and a refusal is an unanswered item. This is a field-contract failure, not a parser, length or timeout failure. COUNTED before fix1: malformed or incomplete fields (P07) on 54 of 89 and 54 of 82 items (one reader 63 of 89), another question answered (P04) on 26 of 89 and 24 of 82. COUNTED after the prompt-only fix1 (interim, first 49 replies, not a score): 16 of 25 CLadder and 17 of 24 Corr2Cause replies still not computed. So prompt text alone is not the cure.
2. Nothing between the prompt and the paid run measured the form-fault rate. No smoke run stood in front of the sealed or paid launches, so a 60 to 70 percent field-fault rate was found by scoring, then by readers, after the money was spent. The same hole let the stored dev36 arms keep empty or non-object replies (3 of 26, 1 of 26, 3 of 36) with no record of which kind they were.
3. The undecided answers of B1 and quote-checked Shimmer (QS) are NOT a form fault. Both blind readers found them reasoned or bare hedges (P09, P10) with 0 reading faults; the bare-model prompt offers an undecided label and the model uses it (B1: 89 of 144 CLadder, 121 of 125 Corr2Cause). Whether those hedges are sound is a separate question (rules 30, 31), not an empty-reply problem.

## 2. Counted tables, per arm and set

Origin categories requested: prompt, output form, parser, length allowance or timeout, field filling, engine refusal. A cell is a count or "0", "not recorded" (no count exists in the hand-backs) or "n/a".

### 2a. Causal sets (CLadder 144 items per arm, Corr2Cause 125 per arm; sizing from CCAUSAL_READABLE_COUNTS.json)

Outcome letters as printed in the counts file: A no answer (undecided or refused), C correct, W wrong, F the file's fourth class (all 4 Corr2Cause E cases are the cut-at-allowance ones; its definition is not in the hand-back, INFERRED to be failed or cut readings).

| Arm, set | A | C | W | F | Reading list | At allowance | Reply held |
|---|---|---|---|---|---|---|---|
| B1 CLadder | 89 | 35 | 20 | 0 | 89 | 0 | 89 |
| B1 Corr2Cause | 121 | 4 | 0 | 0 | 121 | 0 | 121 |
| E CLadder | 79 | 25 | 20 | 20 | 89 (A 70, F 19) | 0 | 89 |
| E Corr2Cause | 78 | 40 | 3 | 4 | 82 (A 78, F 4) | 4 | 82 |
| QS CLadder | 65 | 44 | 35 | 0 | 65 | 0 | 65 |
| QS Corr2Cause | 81 | 41 | 3 | 0 | 81 | 0 | 81 |

Cause per arm and set, from the two blind readers (reader 1 / reader 2; each reads the same reading list). Codes: P02 cut at the allowance, P04 a different question, P05 and P06 reading faults (scorer or reader), P07 malformed or incomplete fields, P08 other, P09 reasoned hedge, P10 bare hedge.

| Arm, set | Items read | Prompt (P04) | Output form / field filling (P07) | Length allowance (P02) | Parser or reader fault (P05, P06) | Genuine hedge (P09 + P10) |
|---|---|---|---|---|---|---|
| B1 CLadder | 89 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 88 / 89 (P09 45/61, P10 43/28; P08 1/0) |
| B1 Corr2Cause | 121 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 121 / 121 (P09 63/102, P10 58/19) |
| E CLadder | 89 | 26 / 26 | 54 / 63 | 0 / 0 | 9 / 0 | 0 / 0 |
| E Corr2Cause | 82 | 24 / 24 | 54 / 54 | 4 / 4 | 0 / 0 | 0 / 0 |
| QS CLadder | 65 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 64 / 65 (P09 25/40, P10 39/25; P08 1/0) |
| QS Corr2Cause | 81 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 81 / 81 (P09 42/67, P10 39/14) |

Engine refusal: E's reading list is the engine's refusals plus unreadable replies. The hand-backs do not split refusal codes before fix1 ("not recorded"); P07 and P04 are the readers' reading of the same events. Reader 1 and reader 2 agree on P04 and on Corr2Cause P07 exactly, and differ by 9 on CLadder P07 (54 vs 63) and 9 on P05 (9 vs 0); the sum P04+P05+P07 is 89 for both readers. Reading faults are about zero on both, so no rescore (D-1305).

Empty or unreadable before the engine: not recorded for E before fix1 (the judge's `parsed` flag is stored but not in the hand-backs). Reason given on the reply: E 0 of 89 and 0 of 82 (the fields arm carries no reason sentence); B1 69 of 89 and 121 of 121.

Post fix1 (interim, first 49 replies of the running machine, E arm, fix1 prompt; relayed live, not a score, not a reading):

| Set | Replies | Unreadable | Cut at allowance | Top-level key absent | Computed | Refused | Refusal codes |
|---|---|---|---|---|---|---|---|
| CLadder | 25 | 3 (JSON decode "Expecting ',' delimiter", none cut) | 0 | n/a | 9 | 13 | not_identified 3, quantities_missing 3, fields_incomplete 2, statement_missing 2, unknown_variable 2, value_invalid 1 |
| Corr2Cause | 24 | 0 | 1 | `hypothesis` 3 | 7 | 17 | statement_missing 9, fields_incomplete 5, no_graph_fits 3 |

Also CLadder: 5 of 22 readable replies used the independence form instead of the graph form. Split by origin, after fix1: field filling and contract choice (closed-world flag, required key, form) = 13 + 17 refusals of 49 (61 percent); output form (invalid JSON) = 3 (6 percent); length allowance = 1 (2 percent); parser = 0; prompt (other question) is now carried inside the refusal codes (not_identified, unknown_variable), not separable.

### 2b. dev36 negotiation advisor (P26, 26 items, 158 scored proposal rows; the stored arms also hold 10 more items for the cloud)

All numbers from S_ND36C_SCORE_R2.json (scorer runner cc7f541d). "Reply not object" is the completeness trace counter; it lumps an empty reply and a non-object reply, and the hand-back does not say which, nor whether any was cut at the allowance ("not recorded").

| Arm | Items | Replies not object (TRACE) | Readable replies on P26 | Proposal rows left unparsed (no_advice reason) | Entries delivered on scored rows | Items with an entry gap |
|---|---|---|---|---|---|---|
| Plain Shimmer, attempt 3 | 26 | 3 | 23 of 26 (text kept 23) | 15 | not in the readable lines | not in the readable lines |
| B1, attempt 3 | 26 | 1 | 25 of 26 | 5 (plus 38 no_piece) | 115 of 153 | 13 |
| Cloud reference (P26 part; 36 items stored) | 26 (36) | 3 of 36 (2 of 26) | 24 of 26 | 21 | 137 of 137 | 0 |
| New Shimmer before the fix 814ce7f8 | 26 | 0 | 26 | 0 | 132 of 158 | 16 |
| New Shimmer C1 8b0e1adb | 26 | 0 | 26 | 0 | 130 of 158 | 18 |

Row arithmetic (COUNTED): the 15 + 5 + 21 unparsed rows are exactly the proposals inside the 3, 1 and 2 unreadable replies (158 - 143 = 15 for 3 replies; B1 158 - 153 = 5 for 1 reply; cloud 158 - 137 = 21 for 2 replies). One unreadable reply costs 5 to 11 proposal rows, each counted wrong under rule 20, so 6 unreadable replies in 78 cost 41 of 474 rows. The new Shimmer arms' missing entries are not model silence: C1's 28 undelivered rows are the 28 entries Python withdrew after a failed unsupported retry (`dropped_after_failed_unsupported_retry` 28, counted as `withdrawn_shown_as_first_written` 28); before the fix it was 26 plus one red-line accept withdrawn (engine or gate refusal, by form: a Python check). Of the new C1 delivery: rationale 130 of 130, strategy kept 25 of 26, `basis_quote` missing on 19 entries (9 items), reasons missing 0.

By origin:

| Origin | Plain Shimmer | B1 | Cloud | New Shimmer (both) |
|---|---|---|---|---|
| Prompt | not recorded | not recorded | not recorded | n/a |
| Output form (non-object, empty) | 3 replies | 1 | 3 (2 on P26) | 0 |
| Parser | 0 read faults | 0 | 0 | 0 |
| Length allowance or timeout | not recorded | not recorded | not recorded | d01 cut at the 26-minute item limit, 0 lost, 0 empty (D-1288), 9 chunks "retry check PASS, lost 0, empty 0" |
| Field filling | not recorded | entry gap 13 items | entry gap 0 | entry gap 16 and 18 items (Python withdrawals) |
| Engine/gate refusal | n/a | n/a | n/a | 28 withdrawn (C1), 27 (before fix) |

INFERRED for the dev36 non-object replies: the new Shimmer arm's position-check step repairs a broken outer object in form (NEG-POSITION-A: fences, trailing commas, a cut tail) or retries once; plain attempt 3 had no such step; the new arms show 0 of 26 non-object. That points to broken or cut JSON at the model output (output form), not the prompt. It would be settled by recording, per reply, the failure kind (`empty_reply`, `no_json_object`, `json_invalid`, `not_an_object`, the names bare_model and causal_probe already use) and `output_tokens` against the allowance; the dev36 arms do not record them, which is itself finding 2.

### 2c. Other sets, checked from this material

SCORE.json (dev36, first pass) reports 9 chunks "answers exit 0, retry checks PASS, lost 0, empty 0" for the new Shimmer. ContraDoc n41: "no missing or empty, coverage 100 percent" (DECISIONS note of 13:10). The causal sets and the dev36 stored arms are the only places where the day's counts show empty, unreadable or incomplete replies. No count exists here for SciTab or SEM-TAB-FACTS.

## 3. What the counts show and what is inferred

COUNTED: E fails on its field contract (P04 plus P07: 80 of 89 CLadder items for reader 1, 89 of 89 for reader 2 whose 9 P05 reading faults are 0; 78 of 82 Corr2Cause items for both readers, the other 4 cut at the allowance); fix1 left 64 to 71 percent of the first 49 replies not computed; invalid JSON is 3 of 49 after fix1; cuts are 4 of 82 before and 1 of 24 after; B1 and QS answer readably in every case counted (0 reading faults) and abstain by choice; the stored dev36 arms have 6 non-object replies of 78 and the new Shimmer arms 0 of 52.

INFERRED: (1) free text is the wrong interface for a closed-world field contract: nothing in decoding forces `complete`, the required keys or the form; (2) the fix1 prompt text could not raise compliance because compliance is a decoding property; (3) a smoke of a few items would have shown a refusal rate above 50 percent before spending (the interim 49 replies show it within the first 25); (4) the stored dev36 non-object replies were broken output form, not the prompt, as above, but this is unproven for lack of the failure kind.

## 4. The gate that is fixed today

`tools/loop/smoke_gate.py` and its proofs `tools/loop/smoke_gate_checks.py` (fixtures only). It reads the fetched replies of the smoke run, applies the bound reader (bare_model's `_without_fences`, `_last_balanced_object`, `_loads`, `length_reached`, the same ones causal_probe.read_fields uses, imported never copied), counts empty, unreadable, cut, missing required field, refused and incomplete (rule 28 spec through `score_completeness.require`), prints counts only and exits 1 when any category is over its threshold (0 by default; `--max CATEGORY=N`). A smoke with no replies is exit 2, never a pass. Proofs: 27 checks, clean passes, each of empty, empty backend, no JSON, invalid JSON, non-object, cut by tokens, cut by flag, missing field, refused, incomplete fails in its own category, thresholds and CLI exits hold; neutralised (classifier finds nothing) 19 checks fail; restored 0 fail. No bound file was changed.

Not built today: the adapter that turns a pass folder (audit/model_replies plus the judge's answers file) into the replies file the gate reads, per set. The gate's `refused` count needs that adapter to carry the judge's `refused` flag; it is item 1 below.

Draft rule line for RULES_20261201.md (the lead writes it):

> 32. Every paid run is preceded by a smoke run that passes tools/loop/smoke_gate.py (Seckin, 3 Dec 2026 16:59, G-20261203-1700, D-1319). The smoke run is a few real items on the same prompts and the same machine kind as the paid run; its fetched replies go through the bound parser and the rule 28 completeness spec; any empty, unreadable, cut, missing-field, refused or incomplete reply above the declared threshold (0 by default) stops the launch. Counts only.

Rule to code map row:

| Rule | Code that reads it | Enforced |
|---|---|---|
| 32 smoke gate before every paid run | tools/loop/smoke_gate.py (proofs tools/loop/smoke_gate_checks.py); the launch step names it in chain.json | Not enforced in code until the chain's preflight calls it (item 2 below) |

## 5. Weighing the three fixes the coordinator listed

| Option | Fixes what | Why not today |
|---|---|---|
| Schema-constrained decoding for the fields arm (DECODING-B exists for the compact producer and four envelope agents) | the invalid JSON, the missing keys, the form choice at the source (structure only; it cannot make the model state `complete: true` truthfully) | changes the bound probe and the pre-registered arm; needs the causal_probe change, a re-seal and a fresh pre-registration, then a smoke. v1.0 step 5. |
| A declared Python normaliser before the engine | key spellings, a misplaced top-level key (`hypothesis`), trailing commas | the engine must not change; it must be a declared pre-engine step in the prereg. It must never set `complete: true` itself: that would invent the closed-world claim the model failed to make, so the 9 + 2 statement_missing refusals are not fixable this way. v1.0 step 5. |
| The smoke gate | would have shown 60 to 70 percent field faults before the paid run | built today. |

## 6. Ready-to-paste section for AFTER_V1_PLAN.md

```
## v1.0 reply-form faults: what was not fixed on 3 December 2026 (D-1319, G-20261203-1700; ROOT_CAUSE_EMPTY_UNREADABLE_20261203.md)

Cause: the causal engine arm fails on its field contract (closed-world flag, required keys, form choice; P04 plus P07 on 80 to 89 of 89 CLadder and 78 of 82 Corr2Cause reading-list items before fix1, 64 to 71 percent of the first 49 replies still not computed after it), and no smoke run measured the form-fault rate before paid runs. Fixed today: tools/loop/smoke_gate.py with fixture proofs and draft rule 32. Not fixed, each with its step:

1. Replies adapter per set (step 1, with rule 32): a tool that builds the smoke gate's replies file from a pass folder (audit/model_replies, the judge's rows, output_tokens against the allowance, refused flag) for causal, dev36, ContraDoc, SciTab and SEM-TAB-FACTS; and the smoke item count and thresholds declared per set in each launch folder.
2. Enforcement of rule 32 (step 1): the chain's preflight (tools/loop/launch_chain.py) refuses a step whose launch folder names no smoke result that passed the gate, as `reading_check` does for measurements; a rule to code map row moves from "not enforced" to enforced.
3. Failure kind and length per reply recorded in every arm (step 5): empty_reply, no_json_object, json_invalid, not_an_object, cut at the allowance, written by every runner and printed by the rule 28 completeness trace instead of the single "reply not object" counter, for the stored dev36 arms too (the 3, 1 and 3 replies are not classifiable today).
4. Schema-constrained decoding for the causal fields arm (step 5): the key set, the closed-world flag as a required boolean and the form choice constrained at decoding (DECODING-B pattern); needs the probe change, a re-seal and a fresh pre-registration.
5. A declared pre-engine normaliser (step 5): form-only repairs (key spelling, misplaced top-level key, trailing comma); never sets the closed-world flag; the engine byte-identical; in the pre-registration.
6. A reply sentence on every refusal (step 5, with the justified abstention bonus, rule 31): the engine's refusal code turned into a sentence by Python, so an engine refusal is a reasoned abstention or a counted fault, never silence.
7. The 1.0 full-set measurement's preparation (before the sealed run): run the smoke gate on every arm and set with the 1.0 prompts at the 2,048-token allowance; the form-fault rate per arm goes into the pre-registration beside the seal hashes; a set whose arm exceeds its declared threshold is not launched. The fix1 result (not a registered result) is read once its run ends and entered as the baseline fault rate.
8. B1 and QS hedges (step 5, rule 30 and 31): not a form fault; B1 undecided on 89 of 144 CLadder and 121 of 125 Corr2Cause is an abstention to be judged by the reasoned-abstention rules, not removed by a prompt change.
```
