# REQUEST_ROLE_B_CONTRADOC_FRESH_DRAW

id: REQ-CDFRESH-DRAW-20261202
written: 2026-12-02 13:58 +0300 (lead helper under D-1179 and D-1184)
answer_by: 2026-12-02 15:00 +0300 (the first line of ACK within 15 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_DRAW\ACK-REQ-CDFRESH-DRAW-20261202.md` (one line: "taken" and the time from your own clock) before step 1.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with `&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an absolute path. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"` call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double quotes) or one `py -3.12 -c` call. No `VAR=x` prefix on any command: no torch is imported here. If a single command is still refused, write the refused command and the refusal text to `_xfer\B_to_lead_dev\CDFRESH_DRAW\BLOCKED.md` and stop.

Unpaid: no model call, no API call, no rented machine, no network. You are role B. Read ROLE_B_GATE.md first and keep its rules. Do not print any document text, label of an id, gold, key or reply. Your answer carries counts, digests and bundle names only, never a document id. Copy every hash from this request character by character.

Purpose (D-1179, pre-registration docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md sections 1 and 2): recount the ContraDoc documents no arm has read, by ids and normalised text hashes, and draw one test set of at most 60 by the committed script `tools/cd_fresh_draw.py`; then stage it as NEWPOOLS did.

Your own NEWPOOLS_DRAW result (1 Dec) found 0 clean documents: 696 directly in sets, and 195 never drawn that you excluded (98 group siblings of D-S100 gate documents, 97 flagged by the D-S100 leakage check). The lead has decided (D-1184) that those 195 may be drawn as tiers, under a fixed "not held out" label, tier 1 before tier 2.

## Lead steps before sending (the lead does these; you do not)

L1. The lead copies `tools/cd_fresh_draw.py` and `tools/cd_fresh_draw_checks.py` (commit 9ec52ac1b288c61de85eb75f7376ec50a54b17cf) into `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_draw\` (called IN below). No pool file is sent: you use your own NEWPOOLS WORK copy.
L2. The lead never reads anything under `_xfer\lead_to_B` back.

## Steps

1. Inputs by SHA-256 (any difference: STOP, write BLOCKED.md, no draw):
   - `IN\cd_fresh_draw.py` 32dcb1ea2acbdfb19124bedbf79e327628a6a307592cd090e55a871dcc4af6e3
   - `IN\cd_fresh_draw_checks.py` fe310bdc265b8e18a4c0bf90e9f650969c04a6cfc2f799e88ba393df0493b528
   - your NEWPOOLS WORK copy of `contradoc\ContraDoc.json` def2213b8c6314353614ddadd0c8bbefeb883a2ccd4ebfcacacf10e8754e158c (the placed pool's digest in SOURCES.json; your raw CRLF copy is not used)
   - your set files: np_cd fresh60 `cloud\newpools_cd_fresh60\set_ids.json` 0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35; BETA_VAL contradoc_val34 set_ids 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05; frozen claim set b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e and quick set 0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1.
2. Fixture checks, once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_draw\cd_fresh_draw_checks.py
```

   Report every line; the last must be "all checks ran clean". Else STOP.
3. Build two files in your work folder `<USER_HOME>\local\shimmer-roles\B\cdfresh_work\` (called WORK), from your own records only:
   - `WORK\used.json` = `{"doc_ids": [...]}`: every ContraDoc document id that any set, draw or arm has used, read or held: the 696 directly in a set (every ContraDoc source list of your NEWPOOLS_DRAW_RESULT.md: BDEV development 184, D-S63 moved 47, the fresh set of 100, the D-S100 gate claim and quick drawn 270, BDRAW1 contradoc_val 71, fix1/fix2/fix3 val and pilot 116, BETA_VAL contradoc_val34 and its 6 removed, BUNT 8, TRIAL40 40), the alpha 8, the development 15, np_cd fresh60, and any ContraDoc set or arm since 1 Dec. Do not put the 195 never-drawn documents in it.
   - `WORK\tiers.json` = `{"group_siblings": [the 98], "leakage_flagged": [the 97]}` from your private exclusion source record.
   Report the counts of each list and each file's SHA-256 only.
4. Draw, once:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\cdfresh_draw\cd_fresh_draw.py --contradoc <WORK copy of ContraDoc.json> --pool-sha256 def2213b8c6314353614ddadd0c8bbefeb883a2ccd4ebfcacacf10e8754e158c --used <USER_HOME>\local\shimmer-roles\B\cdfresh_work\used.json --tiers <USER_HOME>\local\shimmer-roles\B\cdfresh_work\tiers.json --pinned-file np_cd=<fresh60 set_ids.json> --pinned-file val34=<contradoc_val34 set_ids.json> --pinned-file claim=<claim_set_ids.json> --pinned-file quick=<quick_set_ids.json> --size 60 --seed 20261202 --one-per-group --out <USER_HOME>\local\shimmer-roles\B\cdfresh_work\CDFRESH_SET.json --counts <USER_HOME>\local\shimmer-roles\B\cdfresh_work\CDFRESH_COUNTS.json
```

   (every path written out in full). Record every printed line and the exit code. Exit 4: record the REFUSED line, do not run it again, do not edit anything, go to step 6. Exit 0: the printed lines are counts only (pool, used in pool, dropped by text hash, candidates, per tier, drawn, drawn label counts, groups, id-list digest).
5. Staging (exit 0 and drawn at least 20 only; below 20: no staging, go to step 6). Exactly as your NEWPOOLS_BUNDLES CD_FRESH60 group and NEWPOOLS_CLOUD_PROMPTS step 1, from the bound commit e9cccd28 (`refs/remotes/lead/beta-freeze-2` in your code store, a detached worktree, no ref changed; no new git bundle is shipped):
   - set name `cd_fresh_<N>` with N the drawn count; one keyless bundle a document by `tools/stage_workload.py` (STAGE-A: never copy answer_key.json or a build record), bundle names `cd_fresh_<N>_NN` in an order of your own that is neither sorted by id nor by label; `b1\items.json` per bundle;
   - the cloud held layout `cloud\cd_fresh_<N>\held\` and `cloud\cd_fresh_<N>\set_ids.json` in gate_score.set_items' contradoc shape, with the same opaque ids the bundles carry;
   - hand-back folder `_xfer\B_to_lead_dev\CDFRESH_DRAW\bundles\` with the bundles and the cloud folder, as NEWPOOLS did; keep the bundle-to-id map and every key in your sealed pool, never in `_xfer`.
   Report the bundle count, item count, file count, the manifest SHA-256, the staged index SHA-256 and the set_ids.json SHA-256.
6. Hand-back to `_xfer\B_to_lead_dev\CDFRESH_DRAW\`: `CDFRESH_DRAW_RESULT.md` and `CDFRESH_DRAW_DONE.json` with the results of steps 1 to 5 (every digest, the fixture check lines, the list counts, the draw's printed lines and exit code, the staging figures). Copy `CDFRESH_COUNTS.json` there (counts only). Never copy `CDFRESH_SET.json`, used.json, tiers.json, a document id, text or label.
7. STOP. Do nothing further.
