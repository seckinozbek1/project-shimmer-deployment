# ContraDoc near-copy N 20: why arm (d) was not scored (diagnosis, 2 Dec 2026 23:37 +0300)

Helper draft for the lead. Read-only; nothing launched, no role started, nothing committed. Inputs: role B's
hand-back (CDFRESH_SCORE_N20_RESULT.md, DONE.json), the scorer code at 37ffeb70 and e9cccd28 through `git show`, the
prereg CONTRADOC_FRESH_PREREG_20261202.md (FINAL 79e25a12), and a structure-only count over the B3 runs' bus files in
output/light_runs/CD_FRESH_session and NEW_CD_FRESH60_session (key names and counts only; no value, reply text,
label, item id or answer key was printed or opened).

## 1. Cause

Arm (d) does not read B1 at all for its quote. The quote gate reads the quote fields `quote` and `quote_b` on the
B3 (pipeline) run's typed bus records, never on the B1 reply:

- benchmark/baselines/quote_read.py (dab9b6f4, at 37ffeb70) line 74: `QUOTE_FIELDS = ("quote", "quote_b")`; lines
  9 to 19 (docstring): findings are "the B3 run's typed records (logs/agent_bus.jsonl, read by
  benchmark/adapters/common/records.py as the adapters' labeller reads them)".
- quote_read.py lines 170 to 172: `run_records` calls `records.read_records(run_dir, doc, RECORD_SOURCE["B3"])`, the
  bus.
- quote_read.py line 202: `seen_quote = seen_quote or any(quote_fields(r) for r in recs)`, over typed records only.
- quote_read.py lines 279 to 284 (`add_quote`): if no record in the set's runs carries a quote field, the set is
  `quote_scored=False, quote_note="not scored: no quote fields"` and no (d) row is built. rows_capture then writes no
  `d_quote_fallback` row, and cd_fresh_paired.py (37ffeb70) line 252 refuses: "the local file holds no rows of arm
  d_quote_fallback" (exit 4). Its `--not-a-reading` flag (line 386) does not lift that refusal.
- benchmark/adapters/common/records.py (37ffeb70) lines 86 to 95 (`is_typed_record`) and 188 to 189 (`read_bus`): a bus
  item is a record only when it carries `record_verdict` (or is an UNCERTAIN refusal naming a rule), and an item whose
  relation is contradiction, claim_not_met or rule_not_met is a record only with `text_screened` true (INFRA-046).

What the 20 B3 runs hold (structure-only count, all 20 runs, 684 bus lines):

| Session | B3 runs | runs with any item carrying a quote | typed records in all | runs with a typed record carrying a quote |
|---|---|---|---|---|
| CD_FRESH (this set, N 20, e9cccd28) | 20 | 5 | 5 | **0** |
| NEW_CD_FRESH60 (np_cd, D-1182 era, e9cccd28) | 60 | 12 | 24 | 3 |

On this set the six quote-bearing items are dropped by the record reader: five VERIFIER items carry only
`confidence` and no `record_verdict`, and one LEGAL_ANALYST item has a text relation without `text_screened`. The five
typed records that do exist carry no quote. So `seen_quote` stays False for all 20 documents and the pinned reader
refuses by design. On NEW_CD_FRESH60 three runs held a typed record with a quote, so the same reader scored (d)
(0.7833 there, equal to B1).

Answers to the lead's questions:
- Field (d) needs: `quote` or `quote_b` on a typed B3 bus record of the item's rule (quote_read.py lines 102 to 113,
  175 to 179). Not a quote in the B1 reply.
- Does the B1 prompt at e9cccd28 ask for it: the B1 system prompt (benchmark/baselines/b1_prompt.json at e9cccd28,
  line 5 and line 49) tells the model to "quote the passages of the document that bear on it" while reasoning, but its
  answer contract is one JSON line with a label; no quote field. That is irrelevant to (d), because quote_read never
  reads B1 for quotes.
- Did the earlier np_cd reading get its quotes from another prompt form (judge_reason): no. np_cd's (d) also came from
  B3 bus records (the 3 of 60 runs above). judge_reason is the cloud arm's prompt form only; it feeds the cloud
  reference (cloud_rows_capture.py), never quote_read.
- Is it a reading configuration fault: no. `np_cd_first20` is a copy of `cd` in newpools_read.py (lines 108, 110,
  115); there is no "quote source" to declare. The only per-set option, `doc_text_dir` (quote_read.py lines 144 to
  149, 370), changes whether a quote passes, not whether one is seen (line 202). newpools_read.py's `_add_quote`
  (lines 227 to 236) passes `any_quote` through unchanged. The same plan read again gives the same "not scored".

Not a fault by the prereg's mechanical list either: faults 0, never-run 0, both machines gpu_1x_a10 at e9cccd28, every
B3 run `execution_integrity_passed` true, pipeline exit 0. The pipeline simply wrote no typed finding with a quote on
these 20 documents (consistent with pipeline alone at 0 of 16 positives; that figure is role B's, not recomputed
here).

What the declared rule would give if it could run (arithmetic from role B's printed lines, not a score): Shimmer's
label was readable on all 20 ("fallback replacements 0") and differs from B1 on 5 items; with no typed record
carrying a quote, rule 2 (quote_read.py lines 9 to 14, 248 to 260) takes B1 on all 5. So (d) would be B1 item for item.
This is shown only as an explanation; the pinned reader does not print it and nothing below treats it as a figure.

## 2. Options

| | Option | What the prereg says | Cost and time | Effect |
|---|---|---|---|---|
| A | Fix the reading configuration and re-place | Section 4 word 1: one re-placement only "for a mechanical fault, before any figure". Figures for a, b, c and the cloud are printed, so the window is closed; and there is no configuration to fix (section 1). | 0 USD, about 30 min of role B | Would print the same "not scored" again. Not admissible and not useful. |
| A2 | Re-place with a changed reader (e.g. treat "no quote fields" as "every rule-2 item takes B1") | Section 3 pins quote_read build_quote_arm dab9b6f4 and section 8 the scorer set; a reader changed after figures are seen is a post hoc scorer. | 0 USD | Not admissible. |
| B | Paid re-run with "quote form" | A B1 re-run cannot help: (d) never reads B1 for quotes. It would have to be a new B3 (Shimmer-arm) run. The set has been read (look counter 1, section 4 "One look", rule 13), so a second B3 run on the same 20 is a second look and is outside this prereg; it needs its own prereg on unread documents (_41 to _60 stay unread, section 9.1). Under D-1245 a new Shimmer-arm run waits for the Fable review's fix. | About 3.4 USD expected, guard 5.0, caps 7.6 for N 20 on two A10 (section 12.8), plus cloud about 0.4 (cap 3.0); seal 0 (D-1206). About 2.5 to 3 hours from FINAL to figures. | New evidence later, on other documents, with the fixed pipeline; does not rescue this reading. |
| C | Report (d) as not computable, with the label | Rule 20 (every arm gets a number, a gate line beside, never in its place) and QUOTE-CHECKED-A (docs/CLAUDE_REFERENCE.md line 1658; system_read.py lines 84 to 87): "a set whose runs hold no quote field shows (c) in the system's place with the reason". Section 4 word 1: role B's read stopped (step 9, exit 4), so the three comparisons are "not a reading". | 0 USD, the lead's record only (about 15 min) | Honest close of this reading under the rules already declared. |

## 3. Recommendation

Option C. The cause is in the data the frozen pipeline wrote, not in the reader or its configuration, so no
re-placement can change it, and the re-placement window closed when role B printed the a, b, c and cloud figures.
Record:

- (d) row: "quote-checked Shimmer (before the fix): not scored: no quote fields; shown in its place: (c) fallback 0.20
  (4 of 20), coverage 1.000" with the gate line beside it, and the cause sentence: "no B3 run on this set wrote a typed
  finding carrying a quote (5 of 20 runs had quote-bearing items, none of them a record the reader reads)".
- All three comparisons ((d) against B1, (d) against cloud, B1 against cloud): "not a reading" (section 4 word 1:
  role B's read stopped at step 9, exit 4). Figures stay shown (rule 20). The rows_capture line "fallback minus B1
  -25.00 points [-0.5, -0.1], McNemar 0 against 5, p 0.0625" may stand beside, labelled as fallback_read's (c) line,
  not a section 4 comparison.
- No new run on these 20 documents. Hand the finding to the Fable review (D-1245): on this set the pipeline's
  quote-bearing items did not become records (VERIFIER items without `record_verdict`, a text relation without
  `text_screened`). If the fix makes such findings records, a later ContraDoc check is a new Shimmer-arm run on unread
  documents under its own prereg, and it waits for the fix.

## 4. DECISIONS line (draft)

D-1246 (2 Dec 2026, <time from Get-Date> +0300): ContraDoc near-copy N 20, arm (d) not computable. Cause: quote_read.py
(dab9b6f4) reads quote fields only on the B3 run's typed bus records (lines 74, 170 to 172, 202, 279 to 284; records.py
is_typed_record lines 86 to 95); on this set 0 of 20 B3 runs hold a typed record carrying a quote (5 runs had
quote-bearing items, all dropped by the record reader: VERIFIER items without record_verdict, one text relation
without text_screened), so the pinned reader printed "not scored: no quote fields" and cd_fresh_paired refused (exit
4). Not a reading configuration fault (np_cd_first20 declares no quote source; the same read gives the same result)
and not a B1 prompt matter (quote_read never reads B1 for quotes; np_cd's (d) on fresh60 also came from B3 records, 3
of 60 runs). No re-placement: none can change it, and figures for a, b, c and the cloud were printed first (prereg
section 4). Recorded under rule 20 and QUOTE-CHECKED-A (CLAUDE_REFERENCE line 1658): "quote-checked Shimmer (before
the fix): not scored: no quote fields; shown in its place: (c) fallback 0.20 (4 of 20), coverage 1.000"; B1 0.45, cloud
0.65, pipeline alone 0.20 as role B printed them; the three comparisons "not a reading" (role B's read stopped at step
9). No new run on these 20 (a second look); any new ContraDoc Shimmer-arm run is new work on unread documents under its
own prereg and waits for the Fable fix (D-1245). The record-reader finding goes to the Fable review. 0 USD. Diagnosis:
docs/loop/stages/drafts/CDFRESH_ARM_D_DIAGNOSIS_20261202.md.
