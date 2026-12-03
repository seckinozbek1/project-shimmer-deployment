# Corr2Cause columns: options after role B's R2_2 report (draft, 2 December 2026)

Helper draft for the lead, read-only analysis. No dataset row was read, nothing was downloaded, no answer
key was opened. Sources: the adapter and `compare.py` in this checkout, the beta pre-registration, the
plan, the local arms pre-registration, D-1235 and D-1236, role B's names-and-counts report as the lead
relayed it, and the public paper (arXiv:2306.05836v3, ICLR 2024 version: section 3.6 Table 2 and section
3.7 Table 3, read as text from the PDF).

## 1. What the adapter and the draw need, exactly

- `benchmark/adapters/corr2cause/adapter.py:47-50` declares four field names: `input`, `label`,
  `num_variables`, `template`.
- `adapter.py:91-93` (`read_source`) refuses a row that lacks `input`, `label` or `template`. It does
  **not** require `num_variables`: the prereg's line "checks only the columns input, label,
  num_variables and template" (`CAUSAL_PROBE_BETA_PREREG_20261130.md:26`) overstates the code by one
  column.
- `adapter.py:153`: `num_variables` is read with `r.get(VARIABLES_FIELD, "")` into the answer key's
  `extra` only. A file without it builds and draws; the key carries an empty string.
- `adapter.py:123-127` (`relation`): the `template` value must be exactly one of `CLASS_ORDER`
  (`adapter.py:60-61`: `parent`, `child`, `non-parent ancestor`, `non-child descendant`,
  `has_confounder`, `has_collider`), else the row is refused.
- `adapter.py:163-179` (`draw_plan`): groups rows by `relation`, splits every input with `split_input`
  first (`adapter.py:104-113`, the `Premise:` and `Hypothesis:` markers, each exactly once), quota
  `min(50, class size)` per class, then `compare.draw_ids` (`benchmark/adapters/common/compare.py:75-81`:
  ids sorted as strings, `random.Random("20261108:" + class).sample`, sorted). The id is the zero-based
  row position in the file the adapter reads (`adapter.py:96`, `adapter.py:100-101`). The draw writes
  the population count per class into its record (`adapter.py:179`).
- `adapter.py:66-67`: the stratum (`STRATA`, `REWEIGHT_BY`) is `relation`; `headline`
  (`adapter.py:195-210`) reports per relation class from the answer key.
- The label is read only by `_gold` (`adapter.py:116-120`) at build time, into the answer key.

So the only missing piece is `template`. `num_variables` is optional for the code.

The plan already says how the class is to be found: `CAUSAL_PROBE_PLAN.md:80-82` (section 2.2):
"Role B reads the class off the hypothesis template the paper's Table 2 gives; a hypothesis matching no
template, or more than one, is excluded and counted." The prereg's section (b) (`:38`) and the plan's
section 2.4 (`:129`) then name "the release's `template` value", which assumed the Hugging Face schema.
The registered method (section 2.2) and the registered column (section 2.4, prereg (b)) agree on the
Hugging Face copy and part on the Edmond file.

### Two facts from the public paper that bear on every option

1. **Table 2 templates** (verbatim, {Var i} and {Var j} the two variables):
   Is-Parent "{Var i} directly causes {Var j}."; Is-Ancestor "{Var i} causes something else which causes
   {Var j}."; Is-Child "{Var j} directly causes {Var i}."; Is-Descendant "{Var j} is a cause for {Var i},
   but not a direct one."; Has-Collider "There exists at least one collider (i.e., common effect) of
   {Var i} and {Var j}."; Has-Confounder "There exists at least one confounder (i.e., common cause) of
   {Var i} and {Var j}."
   Parent and child share one surface form ("X directly causes Y"). They can be told apart from the
   text only if the generator always takes the pair with i before j; then "earlier letter directly causes
   later letter" is parent and the reverse is child. The ancestor and descendant forms test that
   convention without any label: under it every ancestor hypothesis names the earlier letter first,
   every descendant hypothesis names the later letter first, and every collider and confounder
   hypothesis names the earlier letter first.
2. **Table 3 split sizes**: train 205,734, **dev 1,076**, test 1,162 (by N: dev 6, 42, 72, 482, 474
   for N = 2 to 6). Role B counted 4,526 data rows in `data_v2/data_2class/dev.csv`, about 4.2 times the
   paper's dev split. The member D-1235 named is therefore not the paper's development split as the paper
   sized it; it is the v2 release's dev file. The premise opens "Suppose there is a closed system of N
   variables, ..." (paper section 3.6), so a count by N of that file (input text only) shows how it
   differs, and `num_variables` can be derived from the same line. This needs a sentence in the
   amendment and in section (h)'s limits whatever option is taken.

## 2. Options

### (A) Ask role B for aggregate facts about `data_3class` (the lead's option)

- Asks: the distinct values of `relation` in `data_3class/dev.json` with their counts; whether each
  3class `id` maps to two 2class rows.
- Changes: nothing yet. If `relation` holds the six class names, a later step joins it to the 2class
  rows (new code or a derived file) and needs an amendment; D-1235 said the 3class files stay unopened,
  so D-1237 reverses that for this one read.
- Validity risk, **high as worded**: a three-class NLI file most likely holds an entailment, neutral,
  contradiction label in `relation` (the paper's Figure 2 states the label as "entailment" against
  "non-entailment"; 3class is the usual NLI form). If so, the counts per value are the development
  split's label distribution: an aggregate of answers, which the prereg keeps from everyone before
  scoring (section (h): the valid rate is something "no figure gives"; section (g): the lead reads no
  key). Reading only the distinct value **names** is schema-level and safe; their **counts** are safe
  only when every name is a class name. The id mapping needs a row-level join by role B (counts back
  only): safe, but it is work for a route that is probably dead.
- Time: one role B session, about 20 to 30 minutes, no code. Gives no draw on its own.

### (B) Simple random sample from `data_2class` dev, no strata (the lead's option)

- Changes: adapter code (a draw that does not stratify, a `relation` that does not need `template`;
  `read_source` refuses the file today, `adapter.py:91-93`), so the adapter's registered SHA-256
  (`4006ef95...` in prereg (e) and plan section 9) changes and both tables need an amendment; the
  prereg's (b) table, sub-draw rule ("25 per class"), file order ("the class order above") and (c)
  ("per-class counts"); the local arms prereg section 3 ("25 per class") and its class-balance floor
  lines (`CAUSAL_LOCAL_ARMS_PREREG_20261202.md:106`).
- Validity risk, **medium**: no per-class figure, the published per-relation comparison is lost, the
  draw follows the file's N mix (in the paper's dev, N = 5 and 6 are 89 percent of rows), and
  F1 rests on the natural valid rate with no control. It is a weaker registered design chosen after a
  look at the file's columns (names only, no values), which must be stated.
- Time: code and test about 1 hour, amendment 30 minutes, then role B's phase 1 restart.

### (C) Defer Corr2Cause, report CLadder alone (the lead's option)

- Changes: amendment only; no code. Cloud subset 294 to 144 CLadder questions, parts 1 and 2 only
  (74 and 70), file order without alternation; local arms prereg section 3 to CLadder alone. Label:
  "Corr2Cause not read: its licensed release lacks the class fields."
- Validity risk, **low** for what is reported; the cost is the lost second set. The label as worded is
  not exact if option D works (the class is recoverable from the text, as the plan itself says); a
  truer label is "Corr2Cause not read: its licensed release carries no class column and the class could
  not be read off the hypothesis".
- Time: about 30 minutes. Keeps the CLadder read moving tonight.

### (D) Better option: the plan's own section 2.2 rule, read the class off the hypothesis template

- What it is: what the plan registered before any read. Role B reads each row's hypothesis (the input
  text it reads anyway to build prompts), matches it against Table 2's five surface forms, assigns
  parent or child by letter order if the order test of section 1 holds, and writes a **derived file**
  outside the repository: same rows, same order, columns `input` and `label` copied unchanged,
  `template` the derived class, `num_variables` from the premise's opening line. The adapter reads
  the derived file unchanged, so its registered SHA-256 stays, the draw rule stays, ids stay the row
  positions. The derivation script is new; its SHA-256 goes into the amendment and into role B's seal
  manifest.
- Prereg amendment text (draft, for D-1237's second step, written only after the facts below are back):
  "Corr2Cause's class is read off the hypothesis by the plan's section 2.2 rule (the paper's Table 2
  templates), not from a release column: the Edmond v2 development file carries `input` and `label`
  only. A derivation script (SHA-256 recorded) writes a copy of the file with `template` and
  `num_variables` added, rows and order unchanged, and the adapter (unchanged, SHA-256 as in (e)) reads
  that copy. Parent and child are told apart by the letter order of the hypothesis, which the
  ancestor, descendant, collider and confounder forms showed holds in every row of the file [or: parent
  and child are one stratum, `direct`, of 100 rows, because the order convention did not hold]. The file
  holds 4,526 rows against the paper's 1,076 development rows; it is the v2 release's development
  file, and section (h) states that its N mix differs from the paper's [counts by N]."
- What role B must read: the `input` column of `data_2class/dev.csv` only, never the `label` field;
  counts back only. One step before the derivation: the facts check (section 4 below).
- Validity risk, **low to medium**: the method is the registered one; the risks are (1) the parent and
  child split rests on the order convention, which the facts check tests on four forms with no label;
  if it fails, parent and child merge (an amendment with a smaller stratum count, 5 strata, the
  merged one at 100 to keep 300; or 50 to keep equal shares, 250 in all); (2) a row matching no form
  stops the derivation (the adapter refuses unknown classes; the plan's "excluded and counted" would
  shift ids, so a non-zero count is a stop and a lead decision, not a silent drop); (3) the dev file is
  not the paper's dev split (true for every option).
- Time: facts check one role B session (about 20 to 30 minutes); derivation script and its fixture test
  by the lead or a helper, about 45 minutes, can run in parallel with the facts check; amendment 20
  minutes; then the phase 1 restart.

### (E) A combination worth naming: D first, C as the fallback

If the facts check shows unmatched rows or other surprises, take C for tonight and keep Corr2Cause for
a later decision; CLadder does not wait on Corr2Cause either way, since the two sets are drawn
separately.

## 3. Recommendation

Take **D**, starting with a facts-only role B step that reads the `input` column of the D-1235 file and
nothing else, and fold into it the safe half of A: the distinct `relation` value names of
`data_3class/dev.json`, with counts **only if every name is one of the six class names** (case,
hyphens, underscores and spaces folded, the `Is-`/`Has-` prefixes allowed). If the names are NLI labels,
the 3class route is closed at no cost to blindness. Do not ask for the id mapping now: it matters only if
`relation` turns out to be the class, and then it is a second, row-level join with counts back.

Blindness: reading the distinct value names of a field reads no answer and no row, and is consistent
with the prereg (it is schema, like a column name). Reading their **counts** is consistent only if the
field is not the label; as option A is worded ("with their counts") it would hand the lead the
development split's label distribution if `relation` is the NLI label, which section (g) ("the lead reads
only counts, digests and role C's summary; no item, key or reply reaches it") and section (h) (the valid
rate is not forecast) do not allow. Hence the guard. The hypothesis-form counts, the letter-order counts
and the counts by N read only the input text, which role B reads anyway to build the prompts; the class
counts are what `draw_plan` itself writes into its population record (`adapter.py:179`).

The amendment comes after the facts are back and before any draw, and states that it was written after
a names-only look at the columns and an input-only count, with no label read.

## 4. Lead answer file for role B: `LEAD_ANSWER_R2_3.md` (exact text)

```
# Lead answer R2_3 (D-1237), causal prompts R2, phase 1 step 2

Your R2_2 report is taken (BCAUSAL_COLUMNS_R2_2.json). No data_v2 two-class member carries
`template` or `num_variables`. Before any draw the lead needs facts about the input text only.
Do only what this file says, then stop. No draw, no build, no seal, no model call.

Files you may open: corr2cause_supplementary/data_v2/data_2class/dev.csv (the D-1235 member) and,
for step 3 only, corr2cause_supplementary/data_v2/data_3class/dev.json. No other member.

Rules for every step:
- Never access the `label` field of the CSV in any way (no read, no count, no print). Parse rows
  with csv.DictReader and touch only `input`.
- Never print, write or send any row's text, any variable letter sequence or any row number.
  Counts only.
- Write one Python script for steps 1 to 3 in your own work folder, run it once, and record its
  SHA-256.

Step 1 (data_2class dev, `input` only). For each data row (header not counted), split it with
the adapter's own `split_input` (benchmark/adapters/corr2cause/adapter.py, imported from the code
store, unchanged). Count rows `split_input` refuses. Strip the hypothesis and match it against
these five full-string patterns (Python `re.fullmatch`, case-sensitive):
  direct:      ([A-Z]) directly causes ([A-Z])\.
  ancestor:    ([A-Z]) causes something else which causes ([A-Z])\.
  descendant:  ([A-Z]) is a cause for ([A-Z]), but not a direct one\.
  collider:    There exists at least one collider \(i\.e\., common effect\) of ([A-Z]) and ([A-Z])\.
  confounder:  There exists at least one confounder \(i\.e\., common cause\) of ([A-Z]) and ([A-Z])\.
Report per form: rows matched; rows where the first letter comes before the second in the
alphabet, after it, or equal. Report rows matching no form and rows matching more than one.

Step 2 (data_2class dev, `input` only). Match the start of the premise against
  Suppose there is a closed system of (\d+) variables,
Report the count of rows per N, rows not matching, and rows whose premise does not list exactly
the first N capital letters in order after that phrase (count only).

Step 3 (data_3class dev, key `relation` only). Collect the set of distinct `relation` values.
Fold each value (lower case; hyphens, underscores and spaces removed; a leading "is" or "has"
removed) and compare with the folded six class names: parent, child, ancestor, descendant,
confounder, collider (also "nonparentancestor", "nonchilddescendant"). If and only if every
distinct value folds to one of them, report each value with its count. Otherwise report the
distinct values' names and their number, and no count of any kind. Do not read `premise`,
`hypothesis` or `id`.

Write _handoff\BCAUSAL_FACTS_R2_3.json with: the three steps' counts as above, the script's
SHA-256, the two files' SHA-256 (as already recorded), the time from the clock, and
"label_field_accessed": false. Then write _handoff\BCAUSAL_DONE.json with "status": "stopped",
"step": "R2_3 facts", and stop. The lead decides the stratification (D-1237 step 2) and amends
the registration before any draw.
```

## 5. DECISIONS line (D-1237)

```
- 2026-12-02 HH:MM +0300 D-1237 (causal prereg, Corr2Cause class field; decided by the lead under Part III, no question): role B's R2_2 report shows no data_v2 two-class member with `template` or `num_variables` (data_2class dev: input, label, 4,526 rows; data_3class dev: premise, hypothesis, relation, id, 2,263 records). The adapter needs only `template` (adapter.py:91-93; `num_variables` is optional, :153). The lead takes the plan's own section 2.2 rule (the class read off the hypothesis by the paper's Table 2 templates) over a release column, stratification kept, adapter unchanged, through a derived file outside the repository written by a new script whose SHA-256 the amendment records. First step, facts only: LEAD_ANSWER_R2_3.md (<sha8>) asks role B for input-only counts on data_2class dev (hypothesis form counts, letter order per form, rows matching no form or several, counts by N from the premise's opening line; the label field never accessed) and the distinct `relation` value names of data_3class dev, with counts only if every name is one of the six class names (else names only: an NLI label's counts would be the split's label distribution); D-1235's "3class stays unopened" is lifted for that one key only. Noted: the paper gives 1,076 development rows (Table 3) against this file's 4,526, so the read is on the v2 release's development file and section (h) will say so. Fallbacks, decided when the facts are back and before any draw: parent and child merged into one stratum if the order convention fails; CLadder alone (Corr2Cause deferred, labelled) if rows match no form. Restart start_b_causal_r2_seal4.cmd (<sha8>, role_start_check PASS) after BCAUSAL_DONE_stopped_r2_3 rename.
```

## 6. D-1237 step 2 (D-1240), after role B's R2_3 facts (23:08)

Facts taken from `_handoff\BCAUSAL_FACTS_R2_3.json` (counts only; script 4b528155, file a9707b62):
2,263 data rows (the 4,527 newline count was multi-line fields), `split_input` refused 0; every row matches
exactly one form: direct 753, ancestor 370, descendant 384, collider 378, confounder 378 (no form 0, several 0);
letter order about half and half in every form (direct 377 and 376; ancestor 189 and 181), so the generator
does not keep i before j and parent and child cannot be told apart from the text. Rows by N: 2:6, 3:45,
4:360, 5:852, 6:1,000, no mismatch. data_3class `relation` holds contradiction, entailment, neutral: an NLI
label, no count reported; that file stays closed from now on.

### 6.1 Sizes: keep every downstream count by changing the sub-draw k only

The adapter draws `min(PER_CLASS, class size)` per class, `PER_CLASS = 50` (`adapter.py:62`, `:174`). With
five strata the draw gives **250** (50 per stratum; every stratum holds at least 370 rows before leakage
exclusions). The cloud sub-draw is role B's own script (prereg (b), `:58-63`; request R2 step 5b), not adapter
code, and its k is a registered number, not code. Taking **30 per stratum** in the sub-draw gives 5 x 30 =
**150** Corr2Cause questions, so:

- the 294 questions (144 CLadder + 150 Corr2Cause) stay; the four cloud parts (74, 74, 74, 72), their caps
  (4.99 USD each) and worst cases (17.64 USD) stay; the file order rule (144 alternations, then 6 Corr2Cause
  prompts) stays, cycling five strata instead of six;
- the local arms prereg keeps 294 questions, 588 calls and its cost lines; only its population wording changes;
- no adapter change, so no pin change: `adapter.py` stays at SHA-256 `4006ef95...` (prereg (e), plan section 9,
  B_INPUTS' 35 plan digests, the code bundle c5c18f93 all unchanged).

What changes in numbers: Corr2Cause drawn 300 to **250**; sub-draw k 25 per class to **30 per stratum**;
"150 of 300" to "**150 of 250**". The share asked per stratum rises from half to 60 percent of the drawn.

The alternative that keeps 300 drawn (60 per stratum, or direct at 100) needs `PER_CLASS` and `CLASS_ORDER`
changed in `adapter.py`: a pin change, so a new adapter hash in prereg (e) and the plan's section 9 table, a new
frozen commit and code bundle, new B_INPUTS digests and role B's step 0 re-run. Not recommended: it buys 50
drawn items that the paid read and the local arms never ask.

### 6.2 Stratum names: the adapter's six names force a mapping, no code change

`relation()` refuses any value outside the six `CLASS_ORDER` names (`adapter.py:60-61`, `:123-127`), so the
derived `template` column must use those names. Mapping (written into the amendment and into role C's request):

| Stratum (amendment) | Paper form | `template` value written | Rows |
|---|---|---|---|
| direct (parent or child, not separable) | "X directly causes Y." | `parent` | 753 |
| ancestor | "X causes something else which causes Y." | `non-parent ancestor` | 370 |
| descendant | "X is a cause for Y, but not a direct one." | `non-child descendant` | 384 |
| collider | "There exists at least one collider ..." | `has_collider` | 378 |
| confounder | "There exists at least one confounder ..." | `has_confounder` | 378 |

`child` holds no row: the draw gives it 0 (quota `min(50, 0)`), the population record shows no `child` key, and
`headline`'s `by_relation` (`adapter.py:204-210`) prints `parent` for the direct stratum. The draw seed of the
direct stratum is therefore `20261108:parent` and its sub-draw seed `20261108:cloud:parent`. Every report reads
the label `parent` as "direct (parent or child)". Writing `child` for some direct rows would be a label the
text does not support, so it is never done.

### 6.3 Prereg amendment text (to append to CAUSAL_PROBE_BETA_PREREG_20261130.md as section (i))

```
## (i) Amendment of 2 December 2026 (D-1240): Corr2Cause's class read off the hypothesis

Written after role B reported the development file's column names (input, label) and input-only counts
(R2_3: no label read, no row seen by the lead), and before any draw.

- File. The Corr2Cause development file is data_v2/data_2class/dev.csv of the Edmond zip (D-1235), 2,263
  data rows (SHA-256 a9707b62...). It carries no `template` and no `num_variables` column. It is not the
  paper's development split as the paper sizes it: the paper gives 1,076 development rows (Table 3: by N =
  2 to 6, 6, 42, 72, 482, 474), this file 2,263 (6, 45, 360, 852, 1,000). It is read as "the v2 release's
  development file", and every figure on it is labelled so. Its 360 rows with N = 4 exceed the
  paper's N = 4 development and test rows together (72 + 72 of 720), so unless v2 regenerated the data it
  holds items the paper placed in train or test; overlap with the test file is not checked, since that
  file stays unopened.
- Class. By the plan's section 2.2 rule the class is read off the hypothesis by the paper's Table 2
  templates, not from a release column. Five forms are distinct in text; Is-Parent and Is-Child share one
  form ("X directly causes Y") and the file names the earlier letter first in about half of the rows of
  every form, so the two cannot be told apart. They form one stratum, direct. Strata: direct 753, ancestor
  370, descendant 384, collider 378, confounder 378; no row matched no form or several.
- How the adapter reads it. A derivation script (role B, outside the repository, SHA-256 recorded in
  B_SIZES_CAUSAL.json and CAUSAL_MANIFEST.json) writes a copy of the file, rows and order unchanged, with
  `input` and `label` copied unread and two columns added: `template` (direct as `parent`, ancestor as
  `non-parent ancestor`, descendant as `non-child descendant`, collider as `has_collider`, confounder as
  `has_confounder`) and `num_variables` (N from the premise's opening line). The adapter, unchanged
  (SHA-256 as in (e)), reads that copy for the leakage proof, the draw and the build. The item id is the
  zero-based row position, the same in both files. The label `parent` is read as "direct (parent or
  child)" in every report.
- Sizes. Draw: 50 per stratum, 250 (the adapter's rule unchanged; a stratum short after leakage
  exclusions gives all of its items). Cloud sub-draw: 30 per stratum, 150 (section (b)'s rule, k
  changed from 25 per class). The 294 questions, the file order (five strata cycled), the four parts,
  their caps and worst cases are unchanged. Section (b)'s Corr2Cause row reads "250 | 50 per stratum
  (direct, ancestor, descendant, collider, confounder)"; (c) reads "150 of 250".
- Comparison. The published Corr2Cause figures are on the paper's test split with six classes; this read
  is on a larger development file with five strata. Section (h) holds: the columns are not like for like.
  Overall figures are reported as drawn and reweighted to the file's stratum mix.
```

And for `CAUSAL_LOCAL_ARMS_PREREG_20261202.md` section 3, the same amendment by reference, with the wording
change: "Corr2Cause development split 150 of the 300 drawn (25 per class)" becomes "Corr2Cause v2 development
file 150 of the 250 drawn (30 per stratum, five strata, beta prereg section (i))", and "150 of 300" becomes
"150 of 250". Lines 107 and 117 (the 150's label counts and interval) stand.

### 6.4 Derive script spec (`B\work\derive_corr2cause_template.py`, role B's folder, outside the repository)

- Standard library (`csv`, `re`, `json`, `hashlib`) plus `split_input` and, for the check only,
  `read_source` and `relation`, imported unchanged from `B\code_causal\benchmark\adapters\corr2cause\adapter.py`.
- Input: the D-1235 member (SHA-256 a9707b62..., checked first; a difference is a STOP). Read with
  `csv.DictReader(open(path, encoding='utf-8', newline=''))`.
- Per row: `premise, hypothesis = split_input(row['input'])`; the hypothesis stripped and matched with
  `re.fullmatch` against the five R2_3 patterns; exactly one match, else STOP with the count. `template` from
  the table in 6.2. `num_variables`: the integer of `re.match(r'Suppose there is a closed system of (\d+)
  variables,', premise)`, as a decimal string; no match is a STOP.
- `label`: copied as an opaque string; never compared, counted, branched on or printed.
- Output: `B\work\corr2cause_dev_derived.csv`, UTF-8 without a byte order mark (a BOM would rename the first
  column and the adapter would refuse it), `csv.DictWriter` with fieldnames `input, label, num_variables,
  template`, default quoting (multi-line fields quoted), one output row per input row in the same order.
- Checks, all before handing over, counts and digests only: output rows 2,263; adapter `read_source` on the
  output succeeds and its row count is 2,263; counts of `relation()` over it equal parent 753, non-parent
  ancestor 370, non-child descendant 384, has_collider 378, has_confounder 378; SHA-256 of
  `json.dumps([row['input'] ...])` equal for source and output; the same for the `label` column (digest
  equality only); N counts equal R2_3's. Any difference is a STOP.
- Records: the script's SHA-256, the output's SHA-256 and size into `B\work\CAUSAL_PHASE1.json`,
  `B_SIZES_CAUSAL.json` and later `CAUSAL_MANIFEST.json`.
- Not run by the script: `draw_plan` (the draw is phase 2, after the leakage exclusions).

Note on "continue to the draw": in request R2 the draw (step 5) is phase 2. Phase 1 continues from step 3
(population counts) through 4a (the seal) and STOPs there; the draw comes after the lead's rented leakage
launch. The seal must carry the **derived** file: the pinned check runs the adapter's `leakage --input
<member>` (`tools/loop/causal_b_check.py:13-15`), and `read_source` refuses the original for its missing
`template` (`adapter.py:91-93`). The member keeps the `.csv` suffix (`read_source` branches on it, `:85-86`).

### 6.5 Lead answer file `LEAD_ANSWER_R2_4.md` (exact text)

```
# Lead answer R2_4 (D-1240), causal prompts R2, phase 1 from step 2

Your R2_3 facts are taken (BCAUSAL_FACTS_R2_3.json). Parent and child are not separable, so
Corr2Cause has five strata, the class read off the hypothesis (plan section 2.2; beta prereg
section (i), D-1240). The data_3class files stay closed. Do what this file says, then continue
phase 1 of REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md from step 3 to its STOP after 4a, with the changes
below. Do not draw: the draw is phase 2.

Step 2b (new). Derive the development file. Write B\work\derive_corr2cause_template.py, standard
library plus split_input, read_source and relation imported unchanged from
B\code_causal\benchmark\adapters\corr2cause\adapter.py:
- check the input data_v2/data_2class/dev.csv against SHA-256
  a9707b62c94e9faa52ead949cfb56fe9b60f9fa763184f066af8577bb595f8c8 (else STOP);
- read it with csv.DictReader(open(path, encoding='utf-8', newline=''));
- per row: split_input(row['input']); the stripped hypothesis must fullmatch exactly one of the
  five R2_3 patterns (else STOP with the count); template = direct: "parent", ancestor:
  "non-parent ancestor", descendant: "non-child descendant", collider: "has_collider",
  confounder: "has_confounder"; num_variables = N from
  re.match(r'Suppose there is a closed system of (\d+) variables,', premise) as a decimal
  string (no match: STOP);
- copy `label` as an opaque string: never compare, count, branch on or print it;
- write B\work\corr2cause_dev_derived.csv, UTF-8 without BOM, csv.DictWriter with fieldnames
  input, label, num_variables, template, one row per input row, same order;
- check: 2,263 rows; read_source on the output succeeds with 2,263 rows; relation() counts
  parent 753, non-parent ancestor 370, non-child descendant 384, has_collider 378,
  has_confounder 378; SHA-256 of json.dumps of the input column equal in both files, and of
  the label column equal in both files (digests only); N counts 2:6, 3:45, 4:360, 5:852,
  6:1000. Any difference: STOP.
Record the script's SHA-256 and the output's SHA-256 and size.

Step 3 (column names) is passed by the derived file: input, label, num_variables, template.
From here on "the development file" means B\work\corr2cause_dev_derived.csv everywhere in the
request (population counts, the seal, phase 2's draw and build).

Step 3 (population counts): Corr2Cause row count and count per template value of the derived
file, as above. Counts only.

Step 4a (seal): the Corr2Cause member is the derived file under the flat name
corr2cause_dev_derived.csv; the corr2cause check's input names that member. Add to
CAUSAL_PHASE1.json the original member's name and SHA-256, the derived file's SHA-256 and the
derive script's SHA-256.

Sizes for phase 2 (amended, recorded now so the request reads one way): Corr2Cause draw
expected 250 (50 per stratum: parent, non-parent ancestor, non-child descendant, has_collider,
has_confounder; child 0); cloud sub-draw 30 per stratum, 150; total 294 unchanged; file order
cycles the five strata in that order.

Write into _handoff\B_SIZES_CAUSAL.json the derive results (counts and the three SHA-256
values), write _handoff\BCAUSAL_SEALED.json as step 4a says, and STOP. No row text, no label
count, no item id in anything you send.
```

### 6.6 DECISIONS line (D-1240)

```
- 2026-12-02 HH:MM +0300 D-1240 (D-1237 step 2, causal prereg, Corr2Cause strata; decided by the lead under Part III, no question): role B's R2_3 facts (BCAUSAL_FACTS_R2_3.json, script 4b528155, file a9707b62; label not accessed): 2,263 rows, every hypothesis matches exactly one of the paper's Table 2 forms (direct 753, ancestor 370, descendant 384, collider 378, confounder 378), letter order about half and half in every form, so parent and child are not separable and become one stratum, direct; N counts 6, 45, 360, 852, 1,000 against the paper's 1,076-row development split (6, 42, 72, 482, 474), so the file is read as the v2 release's development file; data_3class `relation` is an NLI label (names only reported) and that file stays closed. Amendment (i) appended to the beta prereg (<sha8>) and section 3 of the local arms prereg amended by reference: role B derives a copy with `template` (direct written as `parent`, ancestor `non-parent ancestor`, descendant `non-child descendant`, `has_collider`, `has_confounder`) and `num_variables` from the premise, label copied unread, derive script and output SHA-256 recorded; adapter unchanged (4006ef95, no pin change); draw 50 per stratum, 250; cloud sub-draw 30 per stratum, 150; 294 questions, four parts and caps unchanged. Answer LEAD_ANSWER_R2_4.md (<sha8>) placed; role B continues phase 1 from step 3 to the seal (the derived file sealed as corr2cause_dev_derived.csv) and stops; restart start_b_causal_r2_seal5.cmd (<sha8>, role_start_check PASS) after BCAUSAL_DONE_stopped_r2_3 rename.
```
