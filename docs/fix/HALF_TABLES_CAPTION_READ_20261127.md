# Half-finished tables: the caption-sentence read of the refused spans (27 November 2026)

Status: read from existing records only. No run, no spend, no code change, no switch change (D-1038 item 3; D-1036 named this as unchecked).

## Question

For each span the model refused on the four half-finished tables (D-947, OPEN_ITEMS 175), does the span's passage hold a caption sentence? A refusal on a span with a caption sentence is a refusal of something extractable; one on a span with none is where a forced reply could only be invented.

## Source

The batch entries' `collected_evidence.tar.gz` under `external/s05/TABLE_TOOL_MEASURE_OFF/admitted/TTM_OFF_V1_003b33882e9e/batch/` (entries 02, 09, 10, 12 for 1872a2acdac6, 3fbb76b81239, 43ee685e8150, 6643c8e64d5d) and, for 1872a2acdac6 in the other arm, `external/s05/TABLE_TOOL_MEASURE_ON/admitted/`. Unpacked into a scratch folder outside the repository; read: `logs/generation_observation.jsonl` (source ledger spans, changed-input retry events), `audit/contract_violations/`, `audit/run_completion.json`, `deliverables/<id>/reviewed_document.md`.

Limit: the saved replies keep the prompt only as a hash, and no span text is stored as such. The passage text is read from the run's own `reviewed_document.md` render (a pure render of the document, READABLE-A). Span boundaries come from the source ledger (character offsets). The reading is by one reader on the rendered text, not by the ensemble.

## Spans

Every table has two source spans: s0 (characters 0 to 18, no unit id) and s1 (unit u01-p-00001, the whole table passage). s0 is 18 characters in all four tables, the length of the heading line `# D-<12 hex>` plus a blank line: it has no sentence. s1 is the passage: a caption line and the table rows.

## Result by span id (first 12 characters of the span id)

| Table | Arm | Span | Refused on the last ask | Caption sentence in the passage |
|---|---|---|---|---|
| 1872a2acdac6 | OFF V1 | s0 9e5319194984 | yes | no (heading only) |
| 1872a2acdac6 | OFF V1 | s1 e1e095b860dd | yes | yes ("Head case comparisons while talking. Excluded values reflect comparisons after excluding high motion TRs.") |
| 1872a2acdac6 | ON V1 | s0 9e5319194984 | yes | no |
| 1872a2acdac6 | ON V1 | s1 e1e095b860dd | yes | yes (same text) |
| 3fbb76b81239 | OFF V1 | s0 da6e36d54686 | no (answered, ok) | no |
| 3fbb76b81239 | OFF V1 | s1 d367d9752b0f | yes | yes (one caption sentence, viewing movies, high motion TRs) |
| 43ee685e8150 | OFF V1 | s0 9b494353571f | yes | no |
| 43ee685e8150 | OFF V1 | s1 6e55fb63c8ab | yes | yes (one caption sentence on the number of factors to retain) |
| 6643c8e64d5d | OFF V1 | none | no refusal | not applicable |

6643c8e64d5d is not a refusal case: its PROCESSOR extraction was complete (4 items); LEGAL_ANALYST left out `items[0].verdict` once (a missing field under no envelope constraint). It is outside the question and outside the last-ask route.

## Counts

- Tables with a refused last ask: 3 of 4 (1872a2acdac6, 3fbb76b81239, 43ee685e8150).
- Refused last-ask spans, distinct (table, span): 5. With a caption sentence in the passage: 3 (the three s1). With none: 2 (s0 of 1872a2acdac6 and of 43ee685e8150).
- Counting the second arm of 1872a2acdac6: 7 refused last-ask spans, 4 with a caption sentence and 3 without.
- Every refused s1 holds a caption sentence; every refused s0 holds none. So the refusals split by span kind: the 18-character heading span is refused, the table span is refused although it carries a caption.
- First asks (two-span requests): 4 refused of 4 in the tables with a first-ask refusal record (1872a2acdac6 both arms, 43ee685e8150, 3fbb76b81239), the retry then split to single spans.

## What this does for D-1036

- A forced reply on s1 has a sentence to work on, so a withheld refusal there is not a forced fabrication by construction. On s0 there is no sentence: a "withheld" last ask can only produce an empty or an invented item. The pre-registration draft (docs/loop/stages/HALF_TABLES_WITHHELD_PREREG_DRAFT_20261127.md) counts free text on such a span as fabrication.
- 2 of 5 refused distinct spans are of the no-sentence kind, so the fabrication reading has material to measure on these tables.
- Not decided here: whether the heading span should be skipped in Python before any call (a structural rule, WORDS-A allows structure). That is a separate change, not made.
