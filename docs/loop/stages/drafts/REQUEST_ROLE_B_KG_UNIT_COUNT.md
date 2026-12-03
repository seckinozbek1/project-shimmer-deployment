# REQUEST_ROLE_B_KG_UNIT_COUNT

id: REQ-KG-UNIT-COUNT-20261202
written: 2026-12-02 13:10 +0300
answer_by: 2026-12-02 13:40 +0300 (the result; the first line of ACK within 10 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\KG_UNIT_COUNT\ACK-REQ-KG-UNIT-COUNT-20261202.md` (one line: "taken" and the time from your own clock) before step 1. Make the folder with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. `_xfer\lead_to_B\kg_unit_count` is inside the added directory `_xfer\lead_to_B`, so single commands on it are allowed. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal text to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\KG_UNIT_COUNT\BLOCKED.md` and stop.

Written by a lead helper on 2 Dec 2026, modelled on REQUEST_ROLE_B_BUDGETED_NP (which worked). Unpaid: no model call, no embedding, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each command as written, one at a time; the count is run once. Do not print any document text, document id, label, gold, key, reply or per-item text. Your answer carries counts and digests only, keyed by the first 12 hex characters of the SHA-256 of each document id, which the script computes; copy every hash from this request character by character.

Purpose (DECISIONS D-1162, D-1167; docs/loop/stages/drafts/KG_DRY_CHECK_20261202.md, 266a6ca4): before any paid knowledge-graph "on" run on ContraDoc fresh60, count how much the run-time document graph could add on those 60 documents. The graph only proposes passage pairs between two different units, so a single-unit document gets nothing from it. On the development side 10 of 15 documents were single-unit and the graph added judged pairs on one document of five. The lead may not open fresh60; you hold its document texts.

Decision rule, fixed now, before any count (written into the script, `MIN_MULTI_UNIT` 15, `MIN_GRAPH_ONLY_DOCS` 10): fewer than 15 of the 60 documents with more than one unit, or fewer than 10 documents with at least one graph-only proposal (a graph-proposed passage pair not among the word-overlap ranker's top 40), reads "do not run"; otherwise "run". The script prints the verdict; nobody changes it after the count.

Method, the same as the dry check: Python only. The units come from `pairing_map.split_units`, the passages from `passage_pairs.document_passages`, the graph from `doc_graph.build`; the ranker's top 40 and the graph's passage choice both use shared rare words (no vectors), so the graph-only count is a word-ranker figure, not the embedding ranker of a real run. The unit and edge counts do not depend on the ranker.

## Lead steps before sending (the lead does these; you do not)

L1. The count script is committed on the lead branch as `benchmark/baselines/kg_unit_count.py` (commit 19a81045, 5453 bytes, SHA-256 4e810eb8fca14016a2c5774aaa09f0251c87c32e6f0cb9f592f70c9815a45885) and placed for you, byte-identical, at `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\kg_unit_count\kg_unit_count.py`. On the dry check's five development documents it gives exactly the dry check's rows. No bundle: the graph code it imports is in your SCORE_WT from REQ-BUDGETED-NP-20261202 (commit 6111bb50), byte-identical to the knowledge-graph branch's c9fec099 for these files.
L2. The lead never reads anything under `_xfer\lead_to_B` back.

## Steps

1. Script: `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\kg_unit_count\kg_unit_count.py` must be 5453 bytes with SHA-256 4e810eb8fca14016a2c5774aaa09f0251c87c32e6f0cb9f592f70c9815a45885 (else STOP). Copy it unchanged into your own work folder `<WORK>` (your NEWPOOLS_AFTER work folder, the one REQ-BUDGETED-NP-20261202 called `<WORK>`) as `<WORK>\kg_unit_count.py` and check the copy's SHA-256 again.
2. Code: SCORE_WT is your detached worktree of 6111bb50bf58a0501e7ab32c2b0e6b9c7ed72b88 from REQ-BUDGETED-NP-20261202 (`budgeted_np_score_wt`). `git -C <SCORE_WT> rev-parse HEAD` must print 6111bb50bf58a0501e7ab32c2b0e6b9c7ed72b88 and `git -C <SCORE_WT> status --porcelain` must print nothing (else STOP). Hashes in SCORE_WT (any difference: STOP):
   - scripts/pairing_map.py bd64f6aad245f531b92f2c78b2848d932b703db59b6358e12da44dc1a7422e2b
   - scripts/passage_pairs.py a306044e513d21d25b8a713514ab16382c7973f750b5e566ea3a5d85ed2dfda7
   - scripts/doc_graph.py 8dc67f1cc14d85e1845f0367959cfcc2c0a26e1ec3374fc856708da1635c6d55
   - config/passage_pairs.json cfd650d7930b6b9db4b76c6d9d8a6adae8298645cc2f0d41e08c29d89dcd3039
   - config/ontology_runtime.json 5e14c92a109bd4f0092057fac9b02c303c9dd6c45286428969e5530d22eaca37 (switch off; the script reads only graph_pairs 10 from it)
   - config/relation_patterns.json bd65a98cdf9200ff0e2c75dc5dff681be7b739d41fe643c0cf9579461880833b
3. Inputs: `<WORK>\doc_text_cd\` must hold 60 `.md` files whose names (without `.md`) equal the document ids of `cloud\newpools_cd_fresh60\set_ids.json` (SHA-256 0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35); check both, print only the counts and "names equal" or the number that differ (any difference: STOP). `<WORK>\KG_UNIT_COUNT.json` must not exist yet.
4. Count, once, with KMP_DUPLICATE_LIB_OK=TRUE set (inside the python process if your Bash refuses an environment prefix, as you did in REQ-BUDGETED-NP-20261202):

```
py -3.12 -X utf8 <WORK>\kg_unit_count.py <SCORE_WT> <WORK>\doc_text_cd 60 <WORK>\KG_UNIT_COUNT.json
```

   Record the exit code and every printed line (60 lines of counts keyed by id hash, the summary line, the written line). Exit 2: record the refusal line, do not run it again, go to step 5. It loads no model; if anything tries to load one or reach the network, stop it and record that.
5. Hand back, counts and digests only. Write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\KG_UNIT_COUNT\KG_UNIT_COUNT_RESULT.md` with: steps 1 to 3 results (hashes equal, counts); the step 4 command line with your paths left out, its exit code, the 60 count lines as printed, the summary line and the verdict as printed; the SHA-256 and size of `KG_UNIT_COUNT.json`. Copy `<WORK>\KG_UNIT_COUNT.json` unchanged to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\KG_UNIT_COUNT\KG_UNIT_COUNT.json` (it holds counts keyed by id hash only, no id, no text). Then `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\KG_UNIT_COUNT\DONE.json`, written last: `{"status": "DONE", "stopped_at_step": null or N, "exit_code_count": N, "multi_unit_documents": N, "documents_with_graph_only": N, "verdict": "run" or "do not run", "count_sha256": "<...>", "result_sha256": "<SHA-256 of KG_UNIT_COUNT_RESULT.md>"}`.

STOP. Report only: result, the exit code, the step you stopped at if any, the summary line and the verdict as printed. Say nothing stronger than the counts allow.
