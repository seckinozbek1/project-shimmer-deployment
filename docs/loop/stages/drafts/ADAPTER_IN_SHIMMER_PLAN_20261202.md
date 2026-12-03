# Shimmer+LoRA as a named second system: plan for the next measurement (draft, 2 December 2026)

Plan only. Nothing here is launched, spent or changed. Development material only. Written from the records
named below; no role folder, no key folder and no held-out set was opened. Before any launch this text becomes a
dated pre-registration section (rule 11) with the hashes filled in, and the money line goes into DECISIONS
(D-1137 item 4).

## 1. The question

Does the supervised LoRA adapter of 1 December (SFT, a2-20261201/adapter_sft, adapter_model.safetensors SHA-256
1abb661c...a34ec3), loaded inside Shimmer, do at least as well as plain Shimmer on table statements it was not
trained on, with no loss elsewhere?

What is known (development data):

- Outside Shimmer, in the training harness, on the 247 SEM-TAB statements of the development slice: adapter
  0.8583 [0.8112, 0.9012] accuracy against plain Shimmer 0.7895 [0.7375, 0.8377]; paired difference interval
  [0.0165, 0.1245] (results/a2-20261201/DEV_TABLE.json).
- Inside Shimmer (commit 3f9b5c67, light path): 5 tables, 29 statements, 23 correct against plain Shimmer 22 on
  the same 29. The adapter loads and runs; the sample decides nothing (DECISIONS, Result 1 Dec 23:13).

## 2. Where the adapter applies: tables and review agents, not the negotiation work

- The loader (scripts/adapter_lora.py at d4e030a0) wraps a model only when its id equals the adapter's base,
  unsloth/phi-4-bnb-4bit, the model of the local_auditor agents (the judge side of document and table review).
- The negotiation advice form loads no group on that model. NEG_DEV_ATTEMPT3_PREREG section A3 already records
  "Shimmer+LoRA: declared and not run" for this code reason. So the adapter cannot move rule 2's main measure,
  the negotiation readings: there Shimmer+LoRA equals plain Shimmer by construction.
- It was trained almost only on table statements (2,400 of 2,509 training rows are SEM-TAB). Its measured gain is
  on tables only. SEM-TAB-FACTS is a side measure under rule 2: no main claim can rest on this result.
- It does touch Shimmer's document review, because the same agents judge passages. The only development proxy in
  these records is 12 ContraDoc documents, where the harness figures are too small to read (plain Shimmer 2 of
  12, adapter 4 of 12). Entry into the beta therefore also needs the "no loss elsewhere" check of section 5.

## 3. What the adapter was trained on, and what may be scored

From external/s05/ADAPTER_LORA_20261201/data_v2 (manifest.json, contamination.json; builder
tools/adapter_lora/build_dev_data.py, split by whole unit with a fixed seed):

| Part | Units | Rows | SEM-TAB | ContraDoc | SciTab | Use |
|---|---|---|---|---|---|---|
| sft.jsonl | 306 | 2,509 | 2,400 | 71 | 38 | trained on (the candidate adapter) |
| grpo.jsonl | 166 | 1,415 | 1,318 | 47 | 50 | training pool of the second adapter (not the candidate); treated as trained on |
| eval.jsonl | 38 | 266 | 247 | 12 | 7 | never trained on; the development slice |

- Never scored as unseen: any SEM-TAB manual-train article, ContraDoc document or SciTab paper in sft.jsonl or
  grpo.jsonl. The builder used every manual-train article it saw (424) except the 55 excluded by id, so outside
  the slice and the sets below there is no unseen manual-train SEM-TAB material left.
- Excluded from training by id, text hash and near-duplicate rule (contamination.json): the NEWPOOLS sets
  (ContraDoc fresh60, SciTab 118, SEM-TAB big and micro), the three beta validation sets, the freeze ids and
  the negotiation prompt texts. These are unseen by the adapter, but they are read sets with their own
  one-look rules and are not used here.
- The development slice is unseen by training but not untouched: it chose SFT over the second adapter, and 29
  of its statements were read in the smoke. Every figure from it is "development, selection seen", never a
  held-out claim.

Items of this measurement (staged already as external/s05/ADAPTER_LORA_20261201/shimmer_staged_v2, 68 items):

| Set | Staged items | Statements or documents | In the headline |
|---|---|---|---|
| SEM-TAB, not yet read with the adapter inside Shimmer | 47 tables | 218 statements | yes |
| SEM-TAB, the 5 smoke tables (adev_002, 003, 008, 009, 011) | 5 tables | 29 statements | no; own line "read before the bar", and inside an all-52 line |
| ContraDoc slice | 12 documents | 12 | no; "no loss elsewhere" check only |
| SciTab slice | 4 tables | 7 claims | no; shown, too small for any reading |

## 4. Arms

| Arm | Code | State |
|---|---|---|
| (a) plain Shimmer, headline comparator | e9cccd28 (tag v1.0-beta-freeze-2), light path | recorded on all 68 items (shimmer_b3_g0 to g3; b3_read_v2_score.json). Not rerun. |
| (L) Shimmer+LoRA, named second system (rule 11) | 3f9b5c67 = e9cccd28 plus the loader d4e030a0 and the switch; diff is 5 files, no other change | recorded on 5 items; 63 to run |
| (b) B1 | as the NEWPOOLS runs (same pin) | not recorded on this slice; needs a B1 passes file built from eval.jsonl without its gold field (step 2) |

- Same pin, weights, engine and decoding for (a) and (L); only the commit differs. If plain Shimmer moves to a
  successor commit, the adapter commit is rebuilt on it and both arms are run again on the same items.
- The harness arm "plain Phi-4" in DEV_TABLE.json is not B1 and is never shown as B1.
- Plain Shimmer has 5 items that ended with integrity not passed (semantic_incomplete: adev_006, 014, 035, 054
  SEM-TAB, adev_062 ContraDoc). They stay as recorded and count wrong in full coverage. The same rule holds for
  (L). A machine fault (failure before any model call) is rerun once under rule 13 and read on its own line.

## 5. The bar, written before any number

Measures on SEM-TAB, per arm: full-coverage accuracy and two-class macro-F1 (an abstention, an empty, unreadable
or failed answer counts wrong), coverage beside each, by tools/adapter_lora/score_dev.py through b3_read.py.
Paired difference (L) minus (a) with a 95 percent paired bootstrap interval clustered by article (24 articles),
seed fixed and written in the pre-registration.

Lines written beside every figure (rules 12 and 19):

| Measure | Line | Interval |
|---|---|---|
| SEM-TAB accuracy, plain Shimmer, 247 statements | 0.7895 (195 of 247) | [0.7375, 0.8377] |
| SEM-TAB macro-F1, plain Shimmer, 247 statements | 0.8046 | [0.7525, 0.8516] |
| SEM-TAB accuracy, plain Shimmer, the 218 headline statements | 0.7936 (173 of 218) | to be computed by role B before the launch |
| SEM-TAB alpha line | not in the adapter records; role B fills it from the alpha records before the launch, or writes "no alpha SEM-TAB figure exists" | with its interval |
| ContraDoc alpha line | 0.875 | from the alpha record, 8 items |
| SciTab alpha line | 0.846 answered, 0.733 full coverage | from the alpha record, 15 items |
| Beta semtab_b30 (three-class, not comparable, shown for context only) | Shimmer no figure; B1 0.7772 | [0.6963, 0.8458] |

Outcome words, fixed now:

1. "Run not valid": fewer than 95 percent of (L) items end exit 0 with integrity passed, or any reply record
   lacks the adapter identity (folder and both file hashes). No score is written.
2. "Not enough": on the 218 headline statements the difference in accuracy or in macro-F1 is below 0, or the
   lower end of either interval is below minus 0.03 (the 3 point margin of NEWPOOLS section 5), or (L) is below
   the SEM-TAB alpha line where one exists. The adapter stays out; the lesson goes to its issue.
3. "Candidate on tables": both differences at or above 0 and both lower ends at or above minus 0.03. "Better
   than plain Shimmer" is said only when the lower end is above 0. With 218 statements in 24 articles a paired
   difference under about 5 points cannot be seen; that sentence stands beside the table.
4. "Enters the beta" needs all of: outcome 3; step 2 done with (L) not below plain Shimmer in correct count on
   the 12 ContraDoc documents and the 7 SciTab claims; the B1 line beside; every reported measure at or above
   its alpha line where one exists (rule 19), worded with the intervals; the negotiation arms shown unchanged
   (same digests with and without the switch). Entry is then a new decision line, a re-seal (a sealed bundle
   picks the adapter up only at its next seal) and a held-out read under its own pre-registration. Nothing in
   this plan reads a held-out set.

No result is called passed, met or beaten. Plain Shimmer is the headline in every table; (L) stands beside it
under its name.

## 6. Machines, chunks and time (light path, A10 at 1.29 USD an hour)

Measured on 1 December:

- Plain Shimmer on this slice, 4 chunks of 17 items: 2,847 to 3,550 item seconds, remote 3,134 to 3,848 s,
  total 3,491 to 4,257 s. Mean per item: SEM-TAB 167 s (max 354), ContraDoc 289 s (max 559), SciTab 156 s.
- Adapter smoke, 5 SEM-TAB tables: 1,041 item seconds (mean 208 s, against 158 s for plain on the same five),
  remote 1,527 s, total 2,033 s. So setup on the machine is about 490 s, and launch, activation and
  termination add about 500 s.
- NEWPOOLS SEM-TAB chunks at e9cccd28 (5 to 7 tables, both arms): remote 2,208 to 4,213 s; Shimmer 146 to
  232 s a table, B1 149 to 319 s a table.
- Negotiation chunks (5 to 6 items) took 88 to 92 minutes; not needed here, since the adapter does not apply.

Step 1 chunks: the 47 SEM-TAB tables in item id order, dealt in turn over 3 machines (16, 16, 15), arm B3
only, commit 3f9b5c67, `light_run.py run --commit 3f9b5c67 --pin PIN --staged .../shimmer_staged_v2 --items ...
--arms B3`, started 65 s apart through a role_starts start file. Per machine: 490 + 16 x 208 = about 3,820 s
remote, about 4,320 s (72 minutes) billed. Read time: T0 plus 100 minutes, fixed before the first launch
(lesson of D-1138: set from measured chunk times). Items unfinished then keep running and are read on their own
line (rule 13). This is above rule 14's 20 minute target for the arms; the cause is money (more machines repeat
the 16 minute fixed cost), and it goes to the status table as such.

## 7. Cost forecast and cap

| Step | What | Machines | Forecast USD | Guard forecast (x 1.3) | Cap USD |
|---|---|---|---|---|---|
| 1 (smallest, recommended first) | (L) on the 47 unread SEM-TAB tables | 3 | 4.65 | 6.05 | 7.50 |
| 2 (only after outcome 3) | (L) on 12 ContraDoc and 4 SciTab items (about 4,100 item seconds); B1 on the 52 SEM-TAB tables (about 230 s a table) | 1 plus 3 | 1.95 plus 4.90 = 6.85 | 8.90 | 10.00 |
| Whole plan | | | 11.50 | 14.95 | 17.50 |

- Money at D-1137: 42.38 USD left under the 700 USD limit, 13 to 19 USD planned ahead of this item, 10 USD held
  back. Step 1 fits (about 4.65). Step 2 runs only if step 1 reads "candidate on tables" and the reaper's
  reading then leaves its cap plus the 10 USD reserve; otherwise it waits and the report says so.
- The forecast line (step, machines, 4.65 forecast, 7.50 cap) is written into DECISIONS before the launch, as
  D-1137 item 4 requires. No API spend: there is no cloud arm on this slice.

## 8. Who scores

- Role B, by script, as items finish (rule 15): tools/adapter_lora/b3_read.py with score_dev.py, both pinned by
  SHA-256 and commit in the pre-registration, into one accumulating file; the table at the read time comes from
  it in one command. The labels are the slice's public development labels in eval.jsonl; no key folder is used.
- The lead does not open replies or interim scores before the read time and takes figures only from role B's
  hand-back. Result and lesson go to the adapter's issue (rule 7) and one Bilgi line.

## 9. If money is short

Step 1 alone answers the question that matters next: does the table gain seen outside Shimmer survive inside
it. Forecast 4.65 USD, cap 7.50 USD, under 8. It can end as "not enough" (the adapter track closes with no
further spend) or "candidate on tables" (step 2 is then worth its 6.85 USD). It cannot by itself put the
adapter into the beta, and it says nothing about the negotiation work.

## 10. Before the launch (no spend)

1. Turn this text into the dated pre-registration section; fill the scorer hashes, the item id list digest, the
   bootstrap seed, the plain Shimmer line on the 218 statements and the SEM-TAB alpha line.
2. Confirm the adapter folder on the persistent file system still matches both hashes (the loader refuses
   otherwise) and that 3f9b5c67 passes the pin's decoding check, as it did in the smoke.
3. Write the forecast line in DECISIONS; open or update the issue; then launch.
