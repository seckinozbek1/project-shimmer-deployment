# #312 counterfactual step, pilot on attempt 4's validation items: pre-registration

Status: written 2 December 2026 from 15:10 +0300 under D-1163 (the counterfactual step queued after attempt 4, measured
in a later dated attempt), D-1193 (sizes under 750: #312 at 2 items per party structure of attempt 4's 40, 3 if
admitted, its own prereg before attempt 4's read) and docs/loop/stages/drafts/PLAN_750_20261202.md item 8 and
section 6 line 3. Committed before attempt 4 launched, so before its read time and before any attempt 4 reply
exists. Lines marked TO_FILL are filled by dated lines in DECISIONS.md before machine N launches, never after any #312
or attempt 4 reply is seen; nothing else in this file changes after its commit.

What was read for this file: issue #312 and its comments; branch cf312/build at 6adabfbb (commit and diff only);
docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md (read, not edited; it is voided by any edit after FINAL and this file
changes nothing in it); PLAN_750_20261202.md; docs/loop/RULES_20261201.md rules 13, 20, 21 and 27; D-1163, D-1171 and
D-1193. No item, card, key, label, reply or score of any attempt was opened.

Rules, in order of rank: docs/loop/RULES_20261201.md; this file; the attempt 4 file as FINAL for every reading rule
this file does not change. This pilot is never part of attempt 4 and changes none of attempt 4's figures, verdicts or
headings.

## 1. Question

Does the counterfactual step of #312 (each proposal entry also gives `if_rejected`: what the advised party is left
with on that article if the proposal is not accepted, named only from the record, and whether that is better or worse
than accepting) (a) get written and well formed, (b) cost time, and (c) move the scored measures of quote-checked
Shimmer, on the items attempt 4 has already read? (a) and (b) are answered in full by exact counts. (c) is a pilot:
only a gross difference can show (section 7).

## 2. Arms

| Arm | What it is | Source |
|---|---|---|
| On (QS with the step) | quote-checked Shimmer exactly as attempt 4's QS (system_advice under benchmark/baselines/neg_advisor_prompt.json, Python's system step with system_audit, then the quote rule with B1 by neg_quote_compose.py), with config/neg_advisor_counterfactual.json switched on for `system_advice` only | run on machine N for this pilot |
| Off (QS) | attempt 4's quote-checked Shimmer (QS) arm, on the same items | attempt 4's read-time line only (rule 13), never its late line |

- Only the on arm runs. B1 is not run again: the on arm is composed with **attempt 4's own B1 replies** for the same
  items, the same bytes, each B1 answers file held to the SHA-256 attempt 4's read-time manifest gives it. The switch
  names `system_advice` alone, so the B1 prompt is unchanged by construction (proved by
  tools/neg_counterfactual_advice_checks.py, check group 2).
- The on commit (TO_FILL, before N's launch): attempt 4's bound commit with the three files of 6adabfbb
  (benchmark/baselines/neg_advisor.py changes, config/neg_advisor_counterfactual.json,
  tools/neg_counterfactual_advice_checks.py) carried onto it, the off-proof's base re-pointed from 3ce59fbd to the
  bound commit, and `enabled` set to true in config/neg_advisor_counterfactual.json by a dated line in that file.
  Its diff against the bound commit is those three files and nothing else; the 16 checks and 2 neutralisations pass
  there, and with the switch off the prompts, schema and reading equal the bound commit's byte for byte. Why carried:
  cf312/build sits on 3ce59fbd, before attempt 4's review fixes (87541262 changed neg_advisor.py), so 6adabfbb itself
  is not run.
- Pinned at 6adabfbb (committed bytes): config/neg_advisor_counterfactual.json
  f6880195932f641be6b704ccc7909c466985f5e3e883332f2940f123c1600d53 (switch off), benchmark/baselines/neg_advisor.py
  87b0183afc0ae2099b03b8b58ccd18c553a2f3eee72943bcbd3531c8cb66760e, tools/neg_counterfactual_advice_checks.py
  283860a8586e9d8b9ea1d6357a695a06ef90f4fa1ba8320e1068c8b6b9f033d5. The on commit's digests: TO_FILL.
- What the step changes on the on arm, and nothing else: one instruction line in the system advice prompt, the
  prompt's `counterfactual` mark, and a required `if_rejected` string (at most 300 characters) in each proposal
  entry of the decoding schema. Model, decoding policy, allowance (6,144), "not sure" option, quote gate, Python
  step, composition rule and scorer are attempt 4's.
- Retries: attempt 4's rule for every arm (rule 21 point 4): no model call is retried; a resume sends only calls never
  sent; one machine-start retry after 60 s is infrastructure only.

## 3. Items: nested seeded order (ids only)

- Pool: attempt 4's 40 v2val_1 headline items, 10 per party structure (two_singles, teams, one_vs_coalition,
  three_or_more; structure computed from declared parties by tools/score_neg_advisor.structure_of).
- Order: tools/cf312_order.py (commit be9b5287, SHA-256 3e4ac486f07518d799d6b29922f5fafaf2099693ad8f6704be946a668e829041;
  checks tools/cf312_order_checks.py 4e51f886603a5eaf518ebcfb6c7b181a90c3d54ea46553d5cdecc75634eb8117, 9 of 9 and one
  neutralisation, PASS on the laptop 2 Dec 15:13). Within each structure, items ordered by SHA-256 of
  "20261202:<item_id>" (UTF-8), ascending. Size k = the first k of every structure, so the sizes are nested:
  - **base: 2 per structure, 8 items**;
  - **larger: 3 per structure, 12 items**, only if the launch rules admit it (section 4);
  - give-way: 1 per structure, 4 items (PLAN_750 section 4, step 5), only if the guard admits nothing larger.
  A structure with fewer items than k gives all it has, the shortfall printed, never filled.
- Who: role S runs `py -3.12 -X utf8 tools/cf312_order.py order --ids <its id and structure list> --out <its folder>
  --expect-count 40 --seed 20261202` after attempt 4's read time, on its own set record (input rows hold item_id and
  structure only; the tool refuses any other key). The lead never opens an item; it receives counts and digests only:
  the input SHA-256, the ids SHA-256 of the 40 (to equal attempt 4's `--expect-ids-sha256` record, TO_FILL from role
  S), and the ids SHA-256 of each size. These go to DECISIONS.md before N's launch.
- The size is chosen once, at N's launch, from the guard reading alone, before any #312 figure exists; it is written
  in DECISIONS.md with that reading.
- Role S stages the on arm's prompts at the on commit for the chosen size as one chunk (`neg_advisor.py build` with
  the switch on, system_advice only, the same build inputs as attempt 4's), with the prompts digest, the count of
  marked prompts (must equal the item count) and the largest prompt's tokens against 24,000: TO_FILL.

## 4. Run: machine N, launch rules, money

- Machine N (PLAN_750 item 8): one gpu_1x_a10 (gpu_1x_a100_sxm4 only if A10 capacity is refused; then the time
  comparison of section 6 is refused, FACTORS-A). #312 is N's first launch; item 9 (the two-sided simulation) follows
  on N by `--reuse`. N launches at step L2 of PLAN_750 section 5: G1 and machine A ended, attempt 4's read time
  passed, this file committed before that read time, the simulation design recorded. #312 uses no API.
- Hold: the first launch's `--hold-minutes 80` covers every job on N (a reuse call does not pass the guard;
  `reuse_refusal` checks only the time left to the deadline, about 1.95 x 80 - 10 = 146 minutes after the start). N is
  launched only when every job on it is staged and pre-registered; it never waits warm for a dependency.
- Run line (base; the same light_run form as attempt 4's chunk launches, from their launch record, with only these
  values changed):

      py -3.12 -X utf8 tools/loop/light_run.py run --commit <on commit> --pin <attempt 4's pin> --install-lock <attempt 4's install.lock> --staged <role S's cf312 staged folder> --items <cf312 chunk name> --arms <as attempt 4's chunks> --b1-passes <as attempt 4's chunks, on-arm passes only> --types gpu_1x_a10 --purpose cf312-pilot --hold-minutes 80 --run-minutes 45 --item-minutes 12 --keep-warm --out external/s05/CF312_PILOT_20261202/runs/on

  Larger size: `--run-minutes 60`; give-way size: `--run-minutes 25`. Hold stays 80 at every size; the larger size is
  admitted only if start-up 12 + its 60 run minutes + item 9's run minutes (from its own record) + both late waits fit
  inside the 146-minute deadline. `--keep-warm` only because item 9 follows; the last job on N runs without
  `--keep-warm`, and if item 9 does not run, this job carries no `--keep-warm` and `light_run.py terminate --name
  <N>` follows if N is still up. A `light_run.py fetch` is scheduled at launch plus run-minutes as the fallback.
  The values in angle brackets: TO_FILL from attempt 4's launch record and role S's staging. `--item-minutes`: 12
  unless attempt 4's own written value is smaller (then that value). Dry plan of the line passes before launch:
  TO_FILL. light_run.py at the lead tip 15:10: fd87235dfccf5cd6f4bc53e1cced483e0e75be3a8f92aff811213e6761320bde
  (attempt 4's prereg named bfa1e453 at 13:00), light_remote.py 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55;
  read again at launch and written beside T0.
- Guard figures (PLAN_750 section 2 to 5, D-1193): N at hold 80, cap 3.35 (0.0419 a hold minute), worst once ended
  (controller bound, kept warm) 3.14, expected 1.8 for items 8 and 9 together. At launch: rule (a) guard committed +
  3.35 + R not yet spent + M 1.5 at most 750; rule (b) closed spend + storage to the beta's end + worst-ended of every
  running machine and of N + every protected item not yet launched + M at most 750 (rule (c) lapses once attempt 4
  has launched). Planned at L2: excess 21.6 of the 22.6 limit. The guard reading and the rule (a) and (b) sums are
  written in DECISIONS.md with the size: TO_FILL.
- Give-way order (PLAN_750 section 4): the larger sizes of items 5 to 9 give way at step 3 (#312 to base), and #312
  to 1 item a structure at step 5. Nothing is dropped; an item the guard does not admit waits for actual spend to free
  room (D-1193).

## 5. Read time (rule 13)

- T0 = N's first launch time. Read time = T0 + 12 (start-up) + run-minutes + late wait (2 x item-minutes + 5) + 25
  (fetch, composition, scoring, margin): with item-minutes 12, base T0 + 111, larger T0 + 126, give-way T0 + 91.
  Written as a clock time in DECISIONS.md with this file's SHA-256 before N's launch, never moved.
- An on-arm item not finished at the read time counts F on the read-time line and is read later on its own line.
- The off arm is read from attempt 4's read-time line only: an item whose QS rows were late or unanswered there is F
  in the off arm here too. A late or unanswered item counts F in both arms; no item is replaced or dropped.
- The lead opens no #312 reply or row before the read time; role S scores as items finish into one file (rule 15).

## 6. Scoring

- Scorer: attempt 4's reading, unchanged, with the pins attempt 4's FINAL record holds; the NEG-READING-A known sample
  runs first and a failure stops with no score. Files (SHA-256, committed bytes at 87541262 and equal at the lead tip
  3271cd8c): tools/neg_reading_check.py 9090998c9d34458896de061c7390170e55ee4ecfe20eb2144984e3e7038d575b, its attempt 4
  reader tools/neg_reading_att4.py f981f5cee154533a00800d64b7c54aa01440aae38ceb6a5bc4a00d40ad261819 on
  config/neg_reading_sample.json e2a63d6d35c8f58ef8513322800c476bb6d417030f9cc5afa44297643702e256; tools/score_neg_advisor.py
  b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92; benchmark/baselines/budgeted_score.py
  a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34; benchmark/baselines/neg_quote_compose.py
  36bcbf59d8c00ba4626dad82a14e8c54b813ebdf543fab1e26c0fca50ab0e936; role S's rows tools outside git, as found on
  disk 2 Dec 15:12: external/s05/NEG_ATT4_LIGHT/nat4_rows.py 474daae0c588cec172644a17cd0401b8e4abe8d03eaedc8fdeabcf6cfb6e07ef,
  nat4_budgeted_rows.py 4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88, test_nat4_rows.py
  9d035ab4be2530ea18a7a31a8452de92f48cbb744c0888b6ca5b558d59ca4f51. Attempt 4's prereg still carries @@ROWS@@,
  @@BUDG@@ and @@TEST@@ for these three; if its FINAL pins differ from the values here, attempt 4's pins hold and the
  difference is written in DECISIONS.md before N's launch (TO_FILL: confirm).
- Scored labels are read by attempt 4's reading at its bound commit: its parse_advice does not read `if_rejected`, so
  the step's text can change no label. The on arm's manifest (on-arm system_advice and system_audit answers, attempt
  4's B1 answers by their attempt 4 digests) is held to `--expect-manifest-sha256` like attempt 4's; that nat4_rows.py
  accepts it (prompts marked counterfactual, QSR and cloud absent and so missing) is shown by role S's unpaid fixture
  run before launch: TO_FILL.
- Per arm and measure (M1, M4, M10) on the chosen items, rules 20 and 21: C, W, A, F; BA = C / (N - min(A, 0.05 N));
  beside it coverage, selective accuracy, escalation rate, strict accuracy, effective reliability, format failure
  rate (at_allowance apart), and the scorer's own figures with BCa intervals (items as clusters, 2,000 resamples,
  seed 20261113), which with 8 or 12 clusters are unstable and said to be. Took-B1 and agree shares beside every
  figure, as attempt 4. The on arm's excess abstentions go to the escalation batch by budgeted_score.py, seed
  20261202, at most 30; the off arm's are attempt 4's and are not drawn again.
- The step's own figures (exact counts, the step's question (a) and (b)), by role S's script with the on commit's
  parse_advice (marked prompts only): proposal entries with `if_rejected` over parsed proposal entries; entries whose
  raw `if_rejected` was empty or over 300 characters (cut by parse_advice); entries saying "not on record"; on-arm
  replies at the allowance against the off arm's on the same items. Time: per item, system_advice plus system_audit
  stage seconds on against off from the light-run status files (stage seconds only), median and maximum; refused if
  the machine types differ (FACTORS-A). The `if_rejected` text is model-written, kept apart, never scored and never
  read by the lead as a result.
- The item-level paired comparison of section 7 is computed from the rows files by a fixture-checked script committed
  before N's launch: TO_FILL.

## 7. Smallest visible difference (method stated before any figure)

Method: an exact two-sided sign test (binomial, p 0.5) on discordant units, alpha 0.05. The smallest split it can
show is 6 to 0 (p 0.031; 5 to 0 gives 0.0625). Two units, both printed:

- items (the clusters attempt 4's scorer resamples; the primary line): an item is discordant on a measure when its
  on-arm share of correct rows differs from its off-arm share; ties drop. Base: 6 of 8 items all one way (75 percent of
  the items); larger: 6 of 12 (50 percent); give-way: nothing can show (4 items).
- rows (key proposals; information only, rows within an item are not independent): a row is discordant when it is C
  in one arm and not C in the other. With R rows per measure, 6 of R. PLAN_750's "about 25 points" is this row figure
  at about 24 rows per measure at base. R per measure and size: role S counts only, before N's launch, TO_FILL.

The step's own question (written, well formed, time added) needs no test: its counts are exact on every item run.

## 8. Outcome words and label

Every figure and table line carries: "pilot; second look at the validation set; off arm from another session and
commit (FACTORS-A)". Attempt 4 is the one validation look (its B7 item 6); this is a second look at the same items,
read against no bar, with no claim verdict and no alpha line.

Per scored measure, on minus off, from the item line of section 7:
- "pilot: higher with the step on these items, not a claim": at least 6 discordant items and all of them up (p < 0.05);
- "pilot: lower with the step on these items": the same, all of them down;
- otherwise "no difference shown (a pilot of N items can show only 6 of N items moving one way)". Never "no
  difference", "passed", "met", "beaten" or "claim".
No-harm line: "more format failures with the step (on n, off m)" when the on arm's F rows on a measure exceed the off
arm's, else "no added format failure".
The step's own question: "if_rejected written on k of n entries; well formed on j of n; time added per item median s
seconds (maximum t)", or "time comparison refused (machine types differ)".

FACTORS-A: the on and off arms differ in four recorded factors: (1) the step (the instruction line, the mark and the
schema field); (2) the commit (on commit against attempt 4's bound commit); (3) the session and machine (another A10
instance, another time); (4) the light_run version read at each launch. Every on-minus-off figure is credited to the
four together, never to the step alone.

## 9. Limits, said beside every figure

- 8 (or 12, or 4) items, 2 (or 3, or 1) per structure; no figure per structure is read.
- Items already read once by attempt 4 (its validation look); this file and the order were fixed before attempt 4
  launched, so no attempt 4 figure shaped them.
- The off arm comes from another run; decoding is the frozen policy, but two runs of the same prompt are not proved
  byte identical, so part of any difference can be run-to-run.
- The `if_rejected` text is not checked for truth; it is counted, never scored.
- Made-up items; Claude family across the generator and the labellers, as attempt 4.

## 10. TO_FILL before N's launch (dated lines in DECISIONS.md)

1. The on commit and its digests; the off-proof and the 16 checks re-run there (section 2).
2. The order record: input SHA-256, ids SHA-256 of the 40 against attempt 4's id digest, ids SHA-256 per size
   (section 3).
3. Role S's staging: prompts digest, marked count, largest prompt's tokens (section 3).
4. The run line's bracketed values, the dry plan, light_run.py and light_remote.py read again (section 4).
5. The guard reading, rule (a) and (b) sums and the size chosen (section 4).
6. T0 and the read time as clock times, with this file's SHA-256 (section 5).
7. Attempt 4's FINAL scorer pins against section 6; role S's unpaid fixture run of the on-arm manifest (section 6).
8. The item-level comparison script, committed with fixture checks (section 6).
9. R rows per measure at the chosen size (section 7).
