# Red lines read from the text (#335) and operator-given red lines used with them (#278): pre-registration DRAFT

Label: pilot, small n. Development items only. Not sealed. Written 13 December 2026, before any reply of this
measurement exists, before any build of its prompts and before any launch. Not FINAL: the lead fills section 2 (ids),
has the file checked, and records its SHA-256 in DECISIONS.md under a decision id with the commit before the first
launch; any edit after that voids the measurement. No pooled figure with another measurement is made.

Sources: issues #335 and #278 (bodies), beta plan section 7B (output/beta_plan/BETA_PLAN_V2_20261212.md), CLAUDE.md
(NEG-REDLINE-A, NEG-ADVISOR-A), docs/CLAUDE_REFERENCE.md#neg-redline-a, RULES_20261201.md (rules 12, 20, 21, 25, 28),
benchmark/baselines/neg_redline_read.py and config/neg_redline_read.json (the code and the bar, both committed on the
branch named in the lead's decision). No item text, key, card or reply was opened to write this file.

## 1. What is measured, and what is not

- #335: can a model, shown only the advised party's own recorded statements (id, round, article, wording), name which
  of them state a red line, so that the names match the red lines the record stores? Python computes recall and
  precision; the model only names ids. This says how well the reading works on these items. It does not say the
  advisor's advice improves, and it makes no claim about real documents.
- #278: on the items that hold operator-given red lines, with the given lines and without them: are the given lines
  used and marked with their source, and does having them change what the reading finds? One comparison, no power
  claim.
- Not measured: any advice outcome, any held-out item, any real-world coverage. The public wording of both issues stays
  at "future direction" unless the bars of section 6 are met.

## 2. Items (ids only)

- Set v2dev_1, the 36 development items of the dev36 runs, the same set whose sorted-id SHA-256 is
  abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff (staged_digests.json `items_sha256` of the
  NEG_DEV36_NEWSHIMMER staging). Every build and score step refuses another id set.
- ID LIST: to be pasted by the lead before the file is hashed (36 ids, sorted). The set sits in a closed role folder
  that the branch that wrote this draft may not read, so the ids are not printed here and that is a precondition, not a
  hidden choice. Items are not added or removed after any reply exists.
- Why these: they are existing development items, drawn under red-line rule v2 (config/neg_synth_v2.json), whose
  records store red lines with a source for each (`earlier_rounds`, or `entered` for the operator's own); about half of
  the items carry entered lines by the rule's item share. The code reads the stored lines from each item's record
  (the advisor's item.json); no answer key is read.
- Expected counts are NOT known to the writer (not read). The build prints them: readable items (an item with no
  statement of its own, such as a game item, is skipped and counted), items holding given lines, stored document lines,
  stored entered lines.
- STOP RULE (written now): if the build shows fewer than 10 stored document-sourced red lines in total, or fewer than 6
  items holding given lines, the measurement is not run on these items. There is NO synthetic top-up in this
  pre-registration: no seed, no generator and no extra item is fixed here, so none may be added after the build. The
  lead reports the counts to the operator; any top-up would be a new, separately costed pre-registration with its own
  seed written before it is drawn. Nothing is built to fill the gap here.
- The 36 items were seen in earlier advice runs. Their stored red lines were part of the advisor's prompt there; this
  reading withholds them and asks a different question. Nothing is selected after results.

## 3. Arms

| Arm | What the model is shown | Items |
|---|---|---|
| document | the party's own statements only | every readable item |
| given | the same statements, plus the operator's given lines apart ("already given, do not list again") | only items that hold given lines (an item with none is the same arm twice and is not asked again) |

The model is the base producer the replay route loads (the same model for both arms, one machine type, one session;
FACTORS-A). The operator's lines are the stored `entered` lines of the items, passed through the existing operator file
(`neg-operator-red-lines-v1`) and held to its SHA-256 in the prompts file. Output of the given arm lists the given
lines (source: the operator's, `entered`) and the model-read lines (source: `read_from_document`, marked model-written,
never promoted); a model-read line with the wording of a given line is listed once, as the given one.

## 4. Measures (all computed by Python from item rows)

Reading (#335), arm document, micro over items, unanswered and unreadable items counted wrong (rule 20):
- R1 recall = named document-sourced lines that the record stores / stored document-sourced lines.
- R2 precision = the same hits / lines named, leaving out named statements the record stores as operator-entered
  (set aside and counted apart, not hits and not false).
- R3 base rate = stored document lines / statements that are not operator-entered (what naming every statement would
  give); R2 must beat it.
- Beside, never a bar: the same figures over every stored line; false names on items with no stored document line;
  unsure ids and how many of them are stored document lines; ids dropped as not the party's own.

Given lines (#278), on items holding given lines:
- G1 marking: given lines lost, listed twice or unmarked, and entries with no declared source (must all be 0).
- G2 coverage of the stored lines, document arm against given arm, and items up, same, down.
- G3 model-read precision (model-read lines that the record stores / model-read lines), document against given, and
  the drop.
- Counts of model-read lines merged into a given line.

## 5. Rule lines

- Rule 12: this is a new measure, there is no alpha figure for it. It is shown alone, with no beside-column claimed.
- Rule 20 (full coverage): every item has a number in every arm. A missing, unreadable or unanswered reply counts wrong
  (hits zero, stays in the denominators), is counted by reason, and the full-coverage figure is the one reported; no
  "not read" outcome exists.
- Rule 21 (abstain means escalate): the reply may put a statement under `unsure`. Unsure ids are not named lines (they
  count as missed for recall and add nothing to precision) and are printed by count, with how many were stored document
  lines, as the escalation figure. `budgeted_score.py` takes item-level outcomes, not line-level ones, so it is not
  applied to a figure here; if the lead wants an item-level outcome (all stored lines found, no false name), say so
  before the hash and it is added to this section.
- Rule 25: nothing heavy on the laptop: the build and the scorer read and write small files; the only model call is
  `run`, on the rented machine.
- Rule 28: log, metric, trace. The score writes the raw record of every item (the reply, what was dropped, the listing
  with sources, the stored lines, the marking checks), every measure of section 4 for both arms, and the item rows
  behind every figure. A missing raw record is a fault found before any figure is reported.
- Rule 29 (outputs read as sentences): the rows file keeps each raw reply and each listed line with its wording, round
  and article; the lead does not open it, an allowed reader checks it by count per pattern.
- LAW-IV and held-out: development items only; the build refuses another split name and any id set but the expected
  one; all files are written outside the repository; benchmark/keys is never opened.

## 6. The bar (fixed here, read from config/neg_redline_read.json, same numbers)

Conventional figures, no evidence for these exact values.
- #335 is met only if R1 >= 0.60 AND R2 >= 0.60 AND R2 >= R3 + 0.15, all micro over the 36 items.
- #278 is met only if G1 is 0 everywhere AND every given-arm item was answered and read AND the drop in G3 is at most
  0.10.
- A figure that cannot be computed (an empty denominator) is a red line in the result with its cause, and the bar is not
  met. Meeting a bar gives the sentence "met on development items, pilot, small n", nothing wider; not meeting it gives
  the figures and the same label.

## 7. Cost and order (see the workload spec draft)

One shared rented-machine session with the other beta measurements; plan estimate 0.8 USD (#335) plus 1.0 USD (#278).
Every RunPod run that costs money waits for the operator's yes (D-1442). Nothing here launches by itself.

## 8. Open points for the checkers

1. The id list of section 2 and its digest.
2. Whether an item-level outcome is wanted for rule 21 (section 5).
3. The route decision named in the workload spec (the replay dispatch hook is a change to a bound file).
