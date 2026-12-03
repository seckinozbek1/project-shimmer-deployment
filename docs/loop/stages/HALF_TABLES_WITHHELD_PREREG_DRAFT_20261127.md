# Pre-registration draft: last_ask_refusal "withheld", development arm (27 November 2026)

Status: DRAFT

Not frozen, no value filled that a run could use, not committed as FINAL. It is written before any measurement (D-1038). The switch stays "admitted"; nothing here flips it.

## 1. Question

Does withholding the refusal object on a changed-input retry's own asks (the last ask a span gets; config contract_decoding.json `last_ask_refusal`) let the four half-finished tables end at exit 0 without the withholding inventing content, and without touching replies that were already valid?

## 2. Arm and scope

- One development-only arm, `last_ask_refusal` "withheld", against the shipped "admitted". Development sets only; never the final test, never a sealed final set.
- Pre-condition: the replay path (for_prompt) never marks a last ask today, so a replay arm would measure "admitted" again (D-1038). The replay arm waits for the design in docs/fix/LAST_ASK_REPLAY_MODE_DESIGN_20261127.md and its two blind Opus agents. The table arm runs the pipeline, where semantic_waves marks the last asks itself, and needs a fresh seal that carries the branch's runtime files.

## 3. Set

- The four half-finished tables: 1872a2acdac6, 3fbb76b81239, 43ee685e8150, 6643c8e64d5d.
- The remaining validation tables of the table tool measurement (38 in all, D-836) for the table figure.
- DEV: the 84 replayed producer rows (75 valid before).
- LEGAL_ANALYST: its 32 valid replies.
- Sets and counts are fixed by the sealed manifests, not by a reader of results.

## 4. Machine

A rented A10 (gpu_1x_a10), the machine type of the earlier table tool and DEV measurements (FACTORS-A refuses cross-machine-type comparison). One launch folder per part, under the loop launch rules.

## 5. Cost

To be priced with tools/loop/step_cost.py before any GO. No figure here.

## 6. Measures (D-1036's six, plus the fabrication reading)

1. The four tables end at exit 0 (semantic_complete true).
2. Per table: the asks withheld, the asks prevented (the model's own top token was the refusal), and the status each was forced into (extracted or empty), from refusal_withheld and refusal_prevented.
3. 0 interventions on replies that were valid at their first ask.
4. DEV still 75 of 84 valid (9 refusals before; no valid row lost).
5. LEGAL_ANALYST with 0 interventions on its 32 valid replies.
6. The table figure with and without the forced replies.
7. Fabrication reading: on a span whose passage holds no caption sentence, a forced reply that carries free-text questions or uncertainty counts as fabrication. The caption-sentence read of the four tables is docs/fix/HALF_TABLES_CAPTION_READ_20261127.md (2 of 5 refused distinct spans are of that kind, the heading span of 18 characters). Caption presence is decided by form (a sentence outside the table rows, ending by form in any script, READER-GAPS-A), never by a keyword table (WORDS-A). Counts and span ids only.

## 7. Headline

The table figure without forced replies (the replies the withholding forced, prevented refusals, are removed from the figure and the item counted as the model's own refusal). The figure with the forced replies is reported beside it and is never the headline. Forced replies are marked model-written, not promoted and not checked by Python (HONEST-OUTPUT-A).

## 8. Rules for reading the result (to be fixed before the first read)

- Measure 3 and 5 must be exactly 0; one intervention on a valid reply holds the flip.
- Measure 4 below 75 holds the flip.
- Measure 7: the bar (a count, ideally 0) is TO_FILL before the first read; a reply of free text on a no-caption span above it holds the flip.
- The headline is read on the item level with a paired interval against "admitted", method TO_FILL.
- No post hoc subset, no figure chosen after the read.

## 9. The flip

Switching "withheld" on needs the operator's word and two blind Opus agents reading the result (agent A and agent B, neither told the other's verdict), the same two-agent rule that held D-1036. A disagreement keeps the safe option (admitted). The decision gets its own D-entry and, if DECODING-B text changes, the operator-ratified amendment path.

## 10. Not in scope

A Python rule that skips a heading span before any call; an instruction change (pinned by EXTRACTION-A); a re-seal other than the one the arm itself needs.

## 11. Fill before FINAL

TO_FILL: sealed set manifests and hashes, the bound commit, measure 7's bar, the interval method, the price line, the run day deprecation reading (model ids read live).
