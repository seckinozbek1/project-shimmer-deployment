# REQUEST_ROLE_B_AL1_DRAW (round 2)

id: REQ-AL1-DRAW-20261202-R2
written: 2026-12-02 (round 2 by a lead helper after blind review 1 of the pre-registration; replaces the 12:46 +0300 version, which named a draw script of your own; the draw now runs by the committed script, by its SHA-256)
answer_by: 2026-12-02 14:02 +0300 (placed 13:02 +0300; the first line of ACK within 15 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\AL1_DRAW\ACK-REQ-AL1-DRAW-20261202-R2.md` (one line: "taken" and the time from your own clock) before step 1.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. `_xfer\lead_to_B\al1_draw` is inside the added directory `_xfer\lead_to_B`, so single commands on it are allowed. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\AL1_DRAW\BLOCKED_R2.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each command as written, one at a time. Do not print any statement text, label, gold, key or reply. Your answer carries counts, ids and digests only; copy every hash from this request character by character. If you ran round 1 (the 12:46 version), keep everything it wrote, overwrite nothing, and use the round 2 names below; report round 1's state (which steps ran, file names and SHA-256) in the hand-back.

Purpose (D-1161, pre-registration docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md section 3, revision 2): draw and stage the test set of active-learning round 1, SEM-TAB micro_3 and micro_4 plus a seeded whole-article top-up from the adapter's grpo pool, disjoint from the 22 worked examples and from everything any arm has run, by the committed script `tools/al1_draw.py`.

## Lead steps before sending (the lead does these; you do not)

L1. The lead copies into `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\al1_draw\inputs\` (called IN below) the files of the table in step 1, from the lead-side paths of the pre-registration section 3, and the two scripts. No bundle: no other code is needed.
L2. SIZE = 47 (option A, D-1164). The maximum table count 52 is inside the script.
L3. The lead never reads anything under `_xfer\lead_to_B` back.

## Steps

1. Inputs by SHA-256 (any difference: STOP, write BLOCKED_R2.md, no draw). Check every file in IN:

| File in IN | SHA-256 |
|---|---|
| al1_draw.py | 8592500fd0e407ced359e4b23acb73a73f6728d38893106a09401085ac89f3d3 |
| al1_draw_checks.py | 57834229247247662080de97d9a68f21c1db66dc10a31b149499b258553c91a4 |
| sets.json | 41ecec177b93991ac8c697ca8fda6f3fd1321341f5c2d880b1696481eca3813d |
| grpo.jsonl | 47a7c33c58b3f0f2176cee0caf849e035c0cd42bd0eec8fc6fa0989587626e9d |
| sft.jsonl | c17480fcf13a60a9d1ff681b8a7592d263f18c17bb03f45e981df1e17b452d07 |
| eval.jsonl | ad3113cbc144aaa92c6899fc94e701624ff137875fc0eede4667e2f92a96e68d |
| manifest.json | 8016d708570b3f210776e2751ec4f5c43a20c12073c724536f8b1e5c9117f3eb |
| contamination.json | eeb8737b7e7064e6421e2ad3f3717edd16f0fbd114809c498a4cc0d0a9bd0d76 |
| excluded_hashes.txt | 06cb3e39715e3a180c38c65e214ccd533e7dd2c04233b9cc467819d66e06547b |
| np_sem_set_ids.json (NEW_SEMTAB_BIG) | 3406902a35be8f57e98972c0a3cbc6d003f1532c109d2223eed5e237248a1445 |
| np_st_set_ids.json | 400b3d87049355ffef2ff229fea3a8830e803dc971405811e40d984b41f39281 |
| np_cd_set_ids.json | 0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35 |
| beta_semtab_b30_set_ids.json | 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550 |
| beta_scitab_val2c_set_ids.json | d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61 |
| beta_contradoc_val34_set_ids.json | 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05 |
| claim_set_ids.json | b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e |
| quick_set_ids.json | 0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1 |
| adapter_step1_index.json | f82a6ed64004fae00ccd0acdc14b4087a31f4eeb916202bb7789c205c90602c1 |
| BATCH_NP.jsonl (the 22 examples) | fa04184217fa2baf92960ad0e7f2cfb0d57ca67992700db1b22914390584d8ba |

   Folders, by folder digest (SHA-256 over the lines "name TAB sha256 LF" of the folder's files sorted by name; for `xml` only names ending in .xml). Compute it with one `py -3.12 -c` call of your own and report it:
   - `IN\xml\` (424 .xml files, the SEM-TAB-FACTS manual-train pool): 329409974a7d5058280ac986b8b0a94a1ac9d81458c5ea4b11b78a876ac3bb08. Also check that your own NEWPOOLS WORK copy of the pool gives the same digest; report both.
   - `IN\example_tables\` (16 files): 793bedda8f0edc60e03f651baf66f7b5931a7088075ce3fe3d59357f2a35063d.
   Also check your own copies where you hold them (your NEWPOOLS_DRAW `sets.json`, your BATCH_NP.jsonl, your data_v2 copy, your BETA_VAL and NEWPOOLS cloud set_ids.json files, your code_gate freeze files) against the same digests and report each as equal or different. A difference: STOP.
2. Fixture checks, once: `py -3.12 -X utf8 IN\al1_draw_checks.py` (it imports al1_draw.py from IN; synthetic data only). Report every line; the last must be "all checks ran clean". Else STOP.
3. Example identity: map the 16 example table files to their SEM-TAB articles (np_sem examples) from your NEWPOOLS plans and doc_text folders; the 22 item ids are the rows of BATCH_NP.jsonl. Write `<WORK>\AL1_EXAMPLE_UNITS_R2.json` as `{"semtab_articles": [<article id>, ...], "scitab_papers": [<paper id>, ...]}` (ids only) and report the ids and the file's SHA-256.
4. Draw, once, with KMP_DUPLICATE_LIB_OK unset (no torch is imported):

```
py -3.12 -X utf8 IN\al1_draw.py --xml-dir IN\xml --sets IN\sets.json --grpo IN\grpo.jsonl --sft IN\sft.jsonl --eval IN\eval.jsonl --manifest IN\manifest.json --contamination IN\contamination.json --excluded-hashes IN\excluded_hashes.txt --examples-batch IN\BATCH_NP.jsonl --examples-tables IN\example_tables --example-units <WORK>\AL1_EXAMPLE_UNITS_R2.json --pinned-file np_sem_set=IN\np_sem_set_ids.json --pinned-file np_st_set=IN\np_st_set_ids.json --pinned-file np_cd_set=IN\np_cd_set_ids.json --pinned-file beta_semtab_b30_set=IN\beta_semtab_b30_set_ids.json --pinned-file beta_scitab_val2c_set=IN\beta_scitab_val2c_set_ids.json --pinned-file beta_contradoc_val34_set=IN\beta_contradoc_val34_set_ids.json --pinned-file freeze_claim_set=IN\claim_set_ids.json --pinned-file freeze_quick_set=IN\quick_set_ids.json --pinned-file adapter_step1_index=IN\adapter_step1_index.json --size 47 --out <WORK>\AL1_SET_R2.json
```

   (IN and WORK written out as absolute paths.) Record every printed line and the exit code. Exit 2 (an input refused) or 3 (a disjointness or content match): record the REFUSED line, do not run it again, do not edit anything, go to step 6. Exit 0: the lines carry counts only (tables, statements, articles, per source, per class; dropped micro articles; the walk) and the output's SHA-256.
5. Staging (exit 0 only). Stage the items of `AL1_SET_R2.json`, one item per table, ids `al1_001` upward in the order of its `tables` list, into `<WORK>\al1_staged_r2\`, by the NEWPOOLS method: `tools/stage_workload.py` for B3 (STAGE-A: never copies answer keys) and the B1 replay prompts by the NEWPOOLS B1 prompt method. Check that the B1 prompt's `b1_prompt_sha256` in every `b1\replay_prompts.json` is ab607fd58393cd0e2a5f67968cd70d2568ba0de0f081b49af1c7500d5f40ccc2 (the pinned B1 prompt, unchanged; its undecided label is "not enough info"). Report the NEWPOOLS worktree's HEAD commit and the stage_workload.py SHA-256 you used, the staged index SHA-256, staged_digests.json SHA-256, the file count, and one length figure for the token check: the largest, over the staged tables, of (characters of the table as rendered in the staged workload) plus (characters of the table's longest claim). Report the number only.
6. Hand-back to `_xfer\B_to_lead_dev\AL1_DRAW\`: `AL1_DRAW_RESULT_R2.md` and `DONE_R2.json` with the results of steps 1 to 5 (every digest, the fixture check lines, the example article and paper ids, the draw's printed lines and exit code, the staging figures, round 1's state if any). Copy `AL1_SET_R2.json` there too (ids and counts only). Never copy statement texts, labels, gold or keys.
7. STOP. Do nothing further.
