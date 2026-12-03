# Pre-registration: labelling of the 18 assembled v2pilot_1 items made so far, with a partial agreement reading (29 November 2026)

Status: DRAFT, not FINAL; nothing here is run until this file is committed with Status FINAL.

It becomes FINAL only when every TO BE FILLED AT FINAL mark below is filled, the GEN_LABEL2 runner has had its rented suite at the bound commit, role S's ordered item list and select summary exist, and this file is committed under its own name (section 2). Nothing in it changes after a label reply exists; a later change is a new dated file. It edits no earlier file. It is based on docs/loop/stages/drafts/GEN_API_V2_LABEL_PREREG_STEP1_DRAFT2_20261129.md (the 6-item development cost step, never run), which stays as it is; where they differ, this file holds for this run only.

Decision ids: D-748 (the hedged-support rule), D-955 (P4: two blind labelling rounds, kappa bar 0.60), D-1013 (the annotators), D-1032 (Fable as the last check), D-1050 (an open intent counted at its cap), D-1057 (the conditional stance computed apart), D-1081 (the 80 USD total and the step sizes), D-1088 (fix and retry), D-1090 (pilot size 24, kappa read on the pilot), D-1091 (conditional rows out of the headline base), D-1092 (v2pilot_1 a plain draw), D-1100 (label the items already made now; the early agreement is a partial reading with its n; the pre-registered pilot reading stays the full 24).

## 1. What this run is
- It labels the pilot items of set v2pilot_1 assembled so far: 18 items, 12 from GEN_API10 pilot step 1 (positions 1 to 22; card 4 abandoned, positions 20 to 22 not started, 6 finished cards not assembled) and 6 from GEN_API10 pilot step 2 (positions 23 to 29; card 23 abandoned) (docs/loop/DECISIONS.md, Progress 17:27 and 18:09). GEN_API10 pilot step 3 (positions 30 to 36) stopped at its abandon_stop and assembled nothing; none of its cards is in this run.
- Which items, a rule fixed before any reply: every assembled item of the two step hand-backs, in recorded seed order (a v2pilot_1 seed is the role S seed base plus offset 42000 plus the position, config/neg_synth_v2.json split.rule, so seed order is position order across the two steps). Role S writes the ordered list from its cards (ids only, never a seed or the base); no other order is used.
  - The 18 item ids, in seed order: TO BE FILLED AT FINAL.
  - The item list digest (SHA-256 of the ids one per line, each line ended by LF, UTF-8; launch.py item_list_sha): TO BE FILLED AT FINAL.
  - The sheets digest (dev_sheets_sha256, from role S's select): TO BE FILLED AT FINAL.
  - The statement rows of the 18 items (select summary positions): TO BE FILLED AT FINAL.
- batch_size 18 and dev_items 18 (the length of item_ids), if the run is one step of 18 (section 6). If it is split into steps of at most 6 items, each step gets its own dated FINAL file under its own name, with its own item list, digest, cap and heading; this file is then the template for those files and is not used as it is.
- Purpose: labels for the pilot set (purpose pilot, sheets file work/sheets_pilot.json), the cost and time per item and per statement on pilot items, and a partial agreement reading (section 4). Development use and pilot use only; never a validation reading or a final test.

## 2. The runner
- external/s05/GEN_LABEL2 (README.txt), laptop only. Role S's steps: select, preflight, label, settle, measure, fable-request, status; the lead's steps: excerpt, open, snapshot, close (lead_steps.py).
- File LF SHA-256 values as found on 29 Nov 2026 18:48 (unchanged since DRAFT2 of the step 1 file; the FINAL file carries each on exactly one line, the only line naming that path):
  - external/s05/GEN_LABEL2/launch.py: 943d2ab1c80c46a02b666fc9a91fbdf2d31fda642f767689a96b5d54f4cb1a55
  - external/s05/GEN_LABEL2/api_sender.py: eb7b91ff529bee10d767c89ee24aa953886058fb509c6eb500b489e72d918dc9
  - external/s05/GEN_LABEL2/lead_steps.py: aeffda0f090c18b13a75594b2c4af10d0799d47c53fd89c8980770f1fcec03d7
  - test_launch.py: 0a59453494d6f427eb186103059fd4d8bd79ba5704d4afa57fb75d6d75f35dc8
  - README.txt: f65cff6a442d1ff5b1bfae70adec10b3ab67aa673cbbdf8d41e8d268e38a30cc
  - The run values file, external/s05/GEN_LABEL2/run_values.json, as filled for this run: TO BE FILLED AT FINAL (the template, every value TO_FILL, is dc951190...).
  If any file changes before the rented suite, the hashes of the files the suite ran replace these: TO BE FILLED AT FINAL.
- FINAL file name and run value prereg_rel: docs/loop/stages/GEN_API_V2_LABEL_PREREG_PILOT_PARTIAL_20261129.md (a file directly under docs/loop/stages/ ending .md; read by git show at prereg_commit in role S's clone). If the FINAL is written on another day, its date and the run value change together.
- Run values for this run (run_values.json):
  - set: v2pilot_1 (purpose pilot);
  - sources: [["gen_api10_pilot_step1", "GEN_API10_PILOT_STEP1", "S_GEN_API10_PILOT_STEP1_V2_HANDBACK.json"], ["gen_api10_pilot_step2", "GEN_API10_PILOT_STEP2", "S_GEN_API10_PILOT_STEP2_V2_HANDBACK.json"]];
  - handback_gen_api10_pilot_step1 and handback_gen_api10_pilot_step2: each file in role S's S_to_lead\GEN_API7_PILOT folder; set_dir_gen_api10_pilot_step1 and set_dir_gen_api10_pilot_step2: expected role S's GEN_API10_PILOT_STEP1\work\sets\v2pilot_1 and GEN_API10_PILOT_STEP2\work\sets\v2pilot_1 (each generation runner's WORK\sets\<set>; role S confirms them in the item-list request). The three default source keys of the template (gen_api7_pilot, gen_api8_main, gen_api9_main) are removed: the runner refuses undeclared keys;
  - select checks for each source: session, set v2pilot_1, complete true, and measure.b_items_assembled (12 and 6) equal to the build files in its set folder; no item in both;
  - item_ids: the list of section 1 (role S's list, copied by the lead);
  - TO BE FILLED AT FINAL: commit, prereg_commit, prereg_sha256, worktree_dir (a role S working copy at the bound commit; the GEN_API4_PILOT clone stays at b7febf48 for GEN_API10), work_dir, to_lead_dir, launch_dir, dev_sheets_sha256, step_cap_usd, cap_round1_usd, cap_round2_usd, cap_settle_usd, refusal_stop, label_max_tokens, deadline_seconds, settle_deadline_seconds, call_margin_seconds, deprecation_checked, run_date, approval_day, standing_approval (D-1081), approval_heading, approval_excerpt_sha256, money_snapshot_sha256, spend_store_sha256, intent_run_id (form gen-label2-<12 hex>), intent_binding_sha256.
- Bound commit: proposed 2a23674d (the landing of wed/label1-config 35a42cb6 after ROUTE_GATE_G_35a42cb6, DECISIONS Progress 15:02). Checked 29 Nov 18:48: it is an ancestor of the lead branch head and of backup-private/lead/night-20261119; config/neg_synth_labeller_v2.json there holds the hedged_condition keys; config/neg_synth_v2.json there declares v2pilot_1; b7febf48 (the generation commit) is its ancestor; no bound file below changed between it and the lead head; its full id is 2a23674dce440d46070866756600db45915a0005, and it is an ancestor of the GEN_API10 pre-registration commits f09f0f0b, 7f1d7d7e and d2c200fa that role S has already fetched, so role S's clone holds its objects. The bound commit as chosen at FINAL: TO BE FILLED AT FINAL.
- Labeller template: config/neg_synth_labeller_v2.json at the bound commit, with the D-1057 mark as its own declared field hedged_condition (the D-748 rule wording, values yes and no). conditional_offer is still asked; it is only counted against the mark in a 2x2 per round pass, counts only, no kappa.
- Annotators (D-1013), the same pair in both rounds; the FINAL line, in the form the runner reads:
- Annotators: claude-opus-4-8, claude-haiku-4-5 (registry tool_roles NEG_SYNTH_ANNOTATORS)
  The live model ids are read from the provider at the call and recorded: TO BE FILLED AT FINAL (run day). A deprecated model stops the run; the deprecations page reading of the run day: TO BE FILLED AT FINAL.
- Rounds and settlement as built: round 1 Opus then Haiku, round 2 Opus then Haiku, over every statement of the 18 items, each call one fresh user message holding one rendered question; a row is open when the four round labels are not all readable and identical; two blind Opus calls each; equal readable labels settle it (agent decision); otherwise it stays open and is listed, no label chosen. A row with a refused round call is never sent again (open_refused, counted).
- Runner limits: PER_STEP_LIMIT_USD 5.00 (launch.py:151): the step cap is strictly under it and the pass caps add up to at most the step cap; api_sender books each call's worst case before the request. Latest start 21:30 on the approval day (launch.py:157), for label and for settle (settle_problems holds the same rule and a deprecations reading dated today), so settle must start by 21:30 on the day label ran.
- "## Bound files" section below, filled at FINAL from the bound commit.

## 3. The conditional rule and the headline base (D-748, D-1057, D-1091: settled)
As in DRAFT2 of the step 1 file, section 3, word for word in substance: a row is conditional when any annotator marked hedged_condition yes in a round pass of either round (the union of the four round passes); the whole conditional row leaves every headline field (each field, the (article, proposal, stance) tuple, all fields, pooled over fields) for each of the four comparisons; the mark is not a headline field (HEADLINE_FIELDS: article, proposal, stance, red_line); the conditional rows are still labelled, settled, listed (work/final_labels.json conditional_rows), sent to the Fable review and counted, their agreement reported apart as counts only, no kappa. Every figure states rows, headline_base_rows and conditional_rows (rows = headline_base_rows + conditional_rows).

## 4. The partial reading and the full 24 reading (D-1100), fixed before any label exists
- The runner computes, in measure, per comparison (round 1 Opus vs Haiku, round 2 Opus vs Haiku, Opus round 1 vs round 2, Haiku round 1 vs round 2) and per headline field, the tuple, all fields and pooled over fields: n, agreement count and Cohen's kappa as an exact fraction, over the headline base. It prints counts only to the console (statements, closed, settled, open); the figures are in work/measure.json and in the hand-back's measure object.
- The partial reading: the figures of this run on its 18 items, reported in FOR_SECKIN as "partial reading, n = 18 items (R statement rows, H in the headline base, C conditional)", the counts taken from measure.json rows_meaning. It is an indicator only. It is not read against 0.60 or any other figure; it sets no bar, scale, threshold, field choice, comparison choice or stopping rule; no sentence states an outcome of it against a bar. It is reported with the words "small sample, partial, not the pre-registered reading".
- The runner's pilot hand-back note says the kappa "is read against the 0.60 bar on a small sample ... under the pilot set's own pre-registration". For this run that bar reading is the full 24 reading below, not this run's figures; the note is read with this file and the runner is not changed for it.
- What the partial figure may not change, so that the full reading is not pre-empted: the labeller template, the annotators, the question rendering, the settlement rule, the conditional rule, the headline fields, the comparisons, the bar 0.60 and the 24-item composition rule stay as fixed in this file and in the pilot set's pre-registrations; none of the 18 items is labelled again, dropped or replaced because of the partial figure. A fault found in the runner or a stop is handled under D-1088 (counted unpaid, one Fable fix, a retry under a new dated file); a retry after a measurement exists relabels nothing already measured.
- The full 24 reading (the pre-registered pilot reading of D-1090, GEN_API10 pilot step files, "Purpose of the set" item 3: Cohen's kappa per declared field on the set's 24 labelled items against 0.60, never lowered, with its item-cluster interval and the words "small sample"): the 18 items of this run plus the next 6 items of v2pilot_1 in seed order, labelled by a later run on the same bound files, template and annotators, its rows pooled with this run's rows. Which comparison and fields are read against 0.60, the pooling step (role S, unpaid; no such step exists in GEN_LABEL2 today: measure computes over one run only, and no item-cluster interval is computed) and the kept-set rule after compare_labels: TO BE FILLED AT FINAL of the full-reading file, written and committed before the later run's first reply. If the 6 further items do not exist (the pilot ends short at position 48), the shortfall is reported and never filled from another set.

## 5. Money
- Claude API total before this run: 19.29 of 80 USD before GEN_API10 pilot step 3 (DECISIONS Progress 18:30), plus step 3's 0.5102 USD, plus the open intent gen-api1-v2-c101729b5b77 counted at its 2.00 USD cap (D-1050): about 21.80 counted. The fresh store reading before this run: TO BE FILLED AT FINAL.
- Labelling cost per item is unmeasured. The plan's assumption is 0.15 to 0.70 USD an item (docs/loop/private/BETA_FINISH_PLAN_20261129.md, Money): 2.70 to 12.60 USD for 18 items. Under the runner's limit (a step cap strictly under 5.00 USD) 18 items fit only at about 0.27 USD an item or less.
- Step cap and heading: an 18-item step is inside D-1081's ceiling ("18 madde 20 dolar") at any cap under 5.00; a step of 1 to 6 items has a cap of at most 2.00. The cap figure: TO BE FILLED AT FINAL (proposed 4.95 for 18 items). The FINAL lines, in the forms the runner reads, are filled at FINAL: the step cap line (two decimals, USD) and the pass caps line (round 1, round 2, settlement; adding up to at most the step cap; only ever lowered).
- A stop on the cap, a deadline, the refusal ceiling, a deprecated model or a dead run is not a measurement: no figure is read from it and no partial reading is reported from it. Under D-1088 the cause is counted unpaid, one Fable writes the shortest fix, and the retry is a new dated file with its own heading line.

## 6. Size of the run (one choice, made at FINAL before any reply)
- (A) One step of 18 items (batch_size 18, cap under 5.00). Fits when the unpaid forecast or a measured cost per item is at or under about 0.27 USD and label ends early enough for settle to start by 21:30 on the approval day.
- (B) Steps of 6 items (cap at most 2.00 each), each with its own FINAL file; the first one also measures the cost per item. The partial reading then needs the pooling step of section 4 for n = 18.
- The choice and its reason: TO BE FILLED AT FINAL.

## 7. Recorded only (no target)
Spent USD, cost per item and per statement, wall time per item and per call, calls and refusals by pass and reason, unread replies by reason, the agreement counts and kappa fractions over headline_base_rows (section 4: an indicator only), the conditional counts apart and the 2x2 of conditional_offer against the mark, open rows and their settlement, the close line.

## 8. Limits, stated plainly
- The items are synthetic, made by a Claude generator (claude-sonnet-4-6) on sampler v2 cards; the annotators are Claude-family models, and a Claude model also sits in the system under test as the cloud reference. Agreement may be inflated by shared habits; the annotators never see the generator's prompt, metadata or model id (D-955; select refuses a sheet carrying labeller.same_family_forbidden_keys).
- Both rounds use the same pair, so the rounds are not independent in model.
- 18 items is a small sample; rows within an item are not independent; with conditional rows out of the base, the headline rests on fewer rows still (its size is stated).
- The 18 items are those the provider let through and the assembler accepted: 2 cards were abandoned as provider-refused and 6 finished cards were not assembled (step 1), so the items are not a random sample of the 29 positions.
- The Fable review (D-1032) of these items is a separate later step under its own heading line; whether it runs before the full 24 reading, and its cap: TO BE FILLED AT FINAL.

## Bound files
TO BE FILLED AT FINAL, at the bound commit, one line each in the form "  - <path>: <LF sha256>". The values at 2a23674d, computed 29 Nov 18:48, for checking at FINAL:
  config/neg_synth_v2.json 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  config/neg_synth_labeller_v2.json cf8ae94b91251a783f1664f686a366eafbce4a8a8accbe8cb7ce47934b7e55f6
  config/agent_registry.json 46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf
  tools/neg_synth_label.py 082aafcc751935130de370d79b7180af65f744de3f1e41ee2caa420ba28be6bd
  tools/neg_synth_api.py 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  tools/neg_synth.py aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  tools/answer_form.py 2f6459dbdfb7ddc500bd101e09a35f4323a1d4d26b3307ae92e16bde1e839f4e

## Still TO BE FILLED AT FINAL
- The 18 item ids, the item list digest, the sheets digest, the statement rows.
- The bound commit's full id; the bound files section; the rented suite result and the runner hashes it ran.
- The size choice (section 6), the step cap and pass caps, refusal_stop, label_max_tokens, the two deadlines, the call margin, the folders and the role S working copy.
- The live model ids and the deprecations reading of the run day; the money reading.
- For the full-reading file: the comparison and fields read against 0.60, the pooling step, the item-cluster interval, the kept-set rule; whether the Fable review runs first.
