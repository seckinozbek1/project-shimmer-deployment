# REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET (DRAFT, not placed, not started)

Written 2026-12-02 by a lead helper under D-1208 (gap 2), for docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md
TO_FILL 4 and section 9.1. Adapted from REQUEST_ROLE_B_NEWPOOLS_CLOUD_PROMPTS.md and
REQUEST_ROLE_B_NEWPOOLS_SEMTAB_CLOUD_PROMPTS.md (both worked) and REQUEST_ROLE_B_CONTRADOC_FRESH_DRAW.md. Unpaid: no
model call, no API call, no rented machine, no network. The lead never reads a set file, a held folder or a prompts
file; it passes their paths to the cloud runner and to the scorer.

id: REQ-CDFRESH-CLOUD-SUBSET-20261202
written: TO_FILL (the lead writes the time from Get-Date in the same command that places the file)
answer_by: TO_FILL (the lead writes it from Get-Date when placing; the ContraDoc cloud arm and the cloud set entry wait for this)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\ACK-REQ-CDFRESH-CLOUD-SUBSET-20261202.md` (one line: "taken" and the time from your own clock) before step 0.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with
`&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an
absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call,
never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes)
or one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal text to
`_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\BLOCKED.md` and stop.

You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each command as written, one at a time. Do not
print, list or copy any item or document id, any document text, label, gold, key or reply, anywhere (screen, log,
result, `_xfer`). Your answer carries counts, digests and bundle names only. Copy every hash from this request
character by character.

Context: your CDFRESH_DRAW hand-back (CDFRESH_DRAW_RESULT.md, 2 Dec 14:12) staged 60 ContraDoc documents as
`cd_fresh_60_01` to `cd_fresh_60_60` in a sealed order (manifest MANIFEST_CDFRESH.json
b572027690d0db641fd5279f0435ab9bcc7871005b291d77ab14d1b147dd4f61, `cloud\cd_fresh_60\set_ids.json`
db9f030b31abcb4243f34f16e622004855749366f5e15dff639889808c1faf4c, staged index cfba6d87). The run uses only the first N
bundles of that order: N 20 (`cd_fresh_60_01` to `_20`) or N 40 (`_01` to `_40`); N is fixed by the lead at launch.
The cloud runner sends every document of the set file it is given, and gate_score.declared_set takes only a set file
whose counts equal its declared entry, so the cloud arm needs one set file of exactly those N documents. The lead
needs both sizes ready, before the launch, for the two sets `cd_fresh_60_first20` and `cd_fresh_60_first40`: the
held layout, the opaque `set_ids.json`, the cloud prompts (judge_direct and judge_reason on B1's own two turns, form
b1, through benchmark/baselines/cloud_reference.py) and the four id-list digests of each. Documents `_41` to `_60` are
not run and stay unread. Nothing else.

Bound commit: e9cccd28 (full id e9cccd287d64a628b7b1bc546bc901fdcb00941c), the one you fetched as
`refs/remotes/lead/beta-freeze-2` in your code store. No new git bundle is shipped. Build from a detached worktree of
it and change no ref.

## Steps

0. Checks (any difference: STOP, write BLOCKED.md, build nothing):
   - `git -C <your code store> rev-parse refs/remotes/lead/beta-freeze-2` prints e9cccd287d64a628b7b1bc546bc901fdcb00941c.
   - Your CDFRESH_DRAW hand-back is unchanged: `MANIFEST_CDFRESH.json` SHA-256
     b572027690d0db641fd5279f0435ab9bcc7871005b291d77ab14d1b147dd4f61, `cloud\cd_fresh_60\set_ids.json` SHA-256
     db9f030b31abcb4243f34f16e622004855749366f5e15dff639889808c1faf4c, and every file the manifest lists matches its
     recorded SHA-256 (report only the count checked and the count differing).
   - `_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\CDFRESH_CLOUD_SUBSET_DONE.json` does not exist.
1. The two document lists, in your own work folder only (`<USER_HOME>\local\shimmer-roles\B\cdfresh_work\`,
   called WORK; never in `_xfer`): through your bundle-to-id map, the opaque document ids of the bundles
   `cd_fresh_60_01` to `cd_fresh_60_20` (first20) and `cd_fresh_60_01` to `cd_fresh_60_40` (first40), the bundle
   number taken from the bundle name, not from any sort of ids. STOP if a bundle name is missing from the map, if a
   list holds a document twice, if a document is not in `cloud\cd_fresh_60\set_ids.json`, or if first20 is not
   wholly inside first40. Print counts only (20, 40, and the count of first20 inside first40).
2. Cloud builds, one a size, `<S>` = `cd_fresh_60_first20` and `cd_fresh_60_first40`, from your CDFRESH_DRAW cloud
   folder `cloud\cd_fresh_60\` (the same build, not a new one; every copied file byte-unchanged):
   - `cloud\<S>\held\`: the held document folders of exactly the documents of the size's list, copied unchanged
     from `cloud\cd_fresh_60\held\`, and one `cloud\<S>\held\items.json` holding exactly the rows of
     `cloud\cd_fresh_60\held\items.json` whose `document_id` is in the list, each row unchanged, in the same order
     (`benchmark` is `contradoc`).
   - `cloud\<S>\set_ids.json` in gate_score.set_items' contradoc shape: exactly the rows of
     `cloud\cd_fresh_60\set_ids.json` whose `document_id` is in the list, each row unchanged, in the same order, under
     the same top key `contradoc`.
   - `cloud\<S>\b1_prompts.json`, written by `py -3.12 -X utf8 <detached worktree>\benchmark\baselines\cloud_reference.py gate-prompts --held <WORK>\cloud\<S>\held --out <WORK>\cloud\<S>\b1_prompts.json`
     run in the detached worktree at e9cccd28 (no provider call; J1's config, both groups, form b1).
   - STOP if `set_ids.json` does not list exactly N documents and N items (20 and 20; 40 and 40), if its items differ
     from `held\items.json`'s items, if the prompts file does not hold exactly one judge_direct and one judge_reason
     prompt an item (40 prompts, 20 a group; 80 prompts, 40 a group) under the documents `set_ids.json` lists, or if
     any item of the size is missing or extra in the prompts file.
   - Keyless: no label, gold, answer, expected, truth, verdict or key field in any delivered file (check by field
     name and by the bundle-to-id map: none of the map's keys appear).
3. Digests the lead needs to pin each size in config/cloud_reference_sets.json, computed in the detached worktree by
   the function the scorer uses (`gate_score.id_list_digest`), over the opaque ids of `cloud\<S>\set_ids.json`, no id
   printed: `document_ids_joined`, `document_ids_lines`, `item_ids_joined`, `item_ids_lines` (sorted ids joined by LF
   with no trailing LF, and one id a line with a trailing LF), the counts `documents` and `items`, and the SHA-256 of
   `set_ids.json`. Check them once by `gate_score.declared_set` on a fixture copy of the sets file in your work folder
   (an entry named `<S>` with these four pins and counts, benchmark contradoc): it must return the same set_sha256 for
   the set file; print only "declared_set ok" or its refusal text. Never write to the config of any checkout.
4. Class split of each size (prereg 9.1 and 9.5), by your own key, counts only: positive and negative documents in
   first20 and in first40. No id, no label of an id.
5. Deliver keyless only to `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\`:
   - `cloud\cd_fresh_60_first20\` and `cloud\cd_fresh_60_first40\`, each with `held\`, `set_ids.json`,
     `b1_prompts.json` (names: letters, digits, `_`, `-`);
   - `MANIFEST_CDFRESH_CLOUD_SUBSET.json`: `{"commit": "e9cccd28", "source": {"manifest_cdfresh_sha256": "b5720276...",
     "set_ids_60_sha256": "db9f030b..."}, "cloud": {"<S>": {"set_ids_sha256", "b1_prompts_sha256", "prompt_count",
     "prompts_per_group", "documents", "items", "first_bundle": "cd_fresh_60_01", "last_bundle": "cd_fresh_60_20" or
     "cd_fresh_60_40", "pins": {"document_ids_joined", "document_ids_lines", "item_ids_joined", "item_ids_lines"},
     "files": {path: SHA-256}}}}` (prompt_count is twice items; write the two source digests in full);
   - `TOKEN_COUNTS_CDFRESH_SUBSET.json` as NEWPOOLS_CLOUD's `TOKEN_COUNTS.json`, keys the two set names, counts and
     digests only: `prompts`, `prompts_per_group`, `documents`, `chars_total`, `chars_max_prompt`,
     `chars_max_document`, `b1_prompt_sha256` (LF SHA-256 of benchmark/baselines/b1_prompt.json at e9cccd28, expected
     25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd), `prompt_digest_cloud`, and
     `prompt_digest_bundles` (from `doc_judge.build --b1` over the handed-back bundles `cd_fresh_60_01` to `_20`, or
     `_01` to `_40`, their workloads and items); the two digests must be equal for each size, else STOP. No Anthropic
     count_tokens call;
   - last, `CDFRESH_CLOUD_SUBSET_DONE.json` beside the folder: `{"status": "DONE", "manifest_sha256": "<SHA-256 of
     MANIFEST_CDFRESH_CLOUD_SUBSET.json>", "token_counts_sha256": "<SHA-256 of TOKEN_COUNTS_CDFRESH_SUBSET.json>"}`;
   - `CDFRESH_CLOUD_SUBSET_RESULT.md`: the step 0 to 4 results (every count and digest, the declared_set line, the
     class split counts), the manifest and DONE SHA-256.
   - Keep the bundle-to-id map, the two document lists and every key in your sealed pool; you score later. Never put
     any of them into `_xfer`.
6. Looks: building is not a look; the look counter of the set stays 0 in your records. Report counts and digests
   only, then STOP.

---

## Notes for the lead (not part of what role B reads; delete before placing)

Placing (after the operator's or the lead's word that this request goes; nothing here is placed or started by the
helper that wrote it): copy this request, notes removed, to `_xfer\lead_to_B\cdfresh_cloud_subset\`; add
`start_b_cdfresh_cloud_subset.cmd` (text below) to docs/loop/private/role_starts/ and to ALLOWED_STARTS.json; start
through tools/loop/role_starter.py (allow-listed, role_start_check PASS, at most two role starts at once). Write
`written` and `answer_by` from Get-Date in the placing command. No file other than the request is shipped: role B
uses its own CDFRESH_DRAW material and its code store at e9cccd28.

After the hand-back (all unpaid):
1. Pin one size: fill the chosen form of docs/loop/stages/drafts/CLOUD_REFERENCE_SETS_CDFRESH_ENTRY_DRAFT.json
   (a8225406, names `cd_fresh_60_first20` and `cd_fresh_60_first40`) from MANIFEST_CDFRESH_CLOUD_SUBSET.json's
   `pins`, `documents` and `items`, with a new decision id; the draft note says how (cloud_reference_checks.py's
   expected set names, check 339 alone). Both sizes may be declared at once; only the size fixed at launch is run.
2. Prompts at the lead tip: as D-1182 did for SEM-TAB (b1_prompts_lead_tip.json 7ea47cdd, prompts hash equal to role
   B's), if cloud_reference.py at the lead tip refuses role B's e9cccd28 prompts file (it accepts only the file
   gate-prompts rebuilds from the held folder), rebuild it at the lead tip from role B's `held\` and compare its
   prompts hash with TOKEN_COUNTS_CDFRESH_SUBSET.json's `prompt_digest_cloud` before any call.
3. `plan` (no call), judge_reason only (D-1195 "N calls"): `py -3.12 -X utf8 benchmark/baselines/cloud_reference.py plan
   --gate-set <SETS>/cloud/<S>/set_ids.json --gate-set-name <S> --gate-held <SETS>/cloud/<S>/held --prompts <prompts>
   --group judge_reason` with `<SETS>` = `<USER_HOME>/local/shimmer-roles/_xfer/B_to_lead_dev/CDFRESH_CLOUD_SUBSET`.
   Cap 3.0 USD (prereg 9.3); expected about 0.36 (N 20) or 0.73 (N 40).
4. The same first-N `set_ids.json` is the set file of the local quote read and of cd_fresh_paired.py's `--set-ids`.
   Open (prereg TO_FILL 5): newpools_read.py b99a3b9e binds reading np_cd to newpools_cd_fresh60, so the local and
   cloud reads of `<S>` need a reading for it before the read time.

Start file text (`docs/loop/private/role_starts/start_b_cdfresh_cloud_subset.cmd`, modelled on
start_b_cdfresh_draw.cmd and start_b_newpools_semtab_cloud_prompts.cmd; KMP_DUPLICATE_LIB_OK because doc_judge.build
and gate-prompts may import torch through the bound tree):

```
@echo off
echo %DATE% %TIME% started>"%~dp0b_cdfresh_cloud_subset_guard.txt"
rem Role B session CDFRESH_CLOUD_SUBSET (D-1208 gap 2; CONTRADOC_FRESH_PREREG_20261202.md TO_FILL 4 and 9.1): from role B's CDFRESH_DRAW material, held layout, opaque set_ids.json, b1_prompts.json and the four id-list pins for cd_fresh_60_first20 and cd_fresh_60_first40 at e9cccd28; counts and digests only; unpaid, no model call, no network.
set CLAUDE_CODE_EFFORT_LEVEL=medium
set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
set BASH_MAX_TIMEOUT_MS=2700000
set CLAUDECODE=
set KMP_DUPLICATE_LIB_OK=TRUE
set HF_HUB_OFFLINE=1
set PYTHONDONTWRITEBYTECODE=1
cd /d <USER_HOME>\local\shimmer-roles\B
if not exist ..\_xfer\lead_to_B\cdfresh_cloud_subset\REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET.md (echo request missing: stop & echo %DATE% %TIME% request missing>>"%~dp0b_cdfresh_cloud_subset_guard.txt" & exit /b 2)
if not exist ..\_xfer\B_to_lead_dev\CDFRESH_DRAW\CDFRESH_DRAW_DONE.json (echo CDFRESH_DRAW hand-back missing: stop & echo %DATE% %TIME% CDFRESH_DRAW hand-back missing>>"%~dp0b_cdfresh_cloud_subset_guard.txt" & exit /b 2)
if exist ..\_xfer\B_to_lead_dev\CDFRESH_CLOUD_SUBSET\CDFRESH_CLOUD_SUBSET_DONE.json (echo CDFRESH_CLOUD_SUBSET DONE exists already: stop & echo %DATE% %TIME% CDFRESH_CLOUD_SUBSET DONE exists already>>"%~dp0b_cdfresh_cloud_subset_guard.txt" & exit /b 2)
echo start %DATE% %TIME% > "%~dp0b_cdfresh_cloud_subset_exit.txt"
claude -p "Read ROLE_B_GATE.md in this folder: your role rules. Then carry out <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_cloud_subset\REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET.md, up to its STOP." --restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "<USER_HOME>\local\shimmer-roles\_handoff" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev" --add-dir "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B" --append-system-prompt-file ROLE_B_GATE.md --settings role_settings_B_GATE.json --permission-mode acceptEdits --model sonnet --effort medium --output-format json > "%~dp0session_result_B_CDFRESH_CLOUD_SUBSET.json" 2> "%~dp0session_err_B_CDFRESH_CLOUD_SUBSET.txt"
echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0b_cdfresh_cloud_subset_exit.txt"
```
