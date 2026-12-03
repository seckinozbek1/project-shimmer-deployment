# Causal cloud read by role R, 269 prompts: place and start steps for the lead (draft, 3 December 2026 00:56 +0300)

Prepared by a lead helper. Nothing placed, opened, started, spent, committed or pushed. Rules: D-1216 (API cap, four
parts at 4.99, total = spent + open caps + 20.00, at most 160), D-1224 (role R's store form), D-1245 (3) and D-1247
(the cloud arm goes now, not tied to the Shimmer fix), D-1262 (269 stands). Not the 750 Lambda limit: this is API
spend in the cloud reference store, with its own 160 ceiling.

Files:

| File | SHA-256 | What |
|---|---|---|
| `docs/loop/stages/drafts/REQUEST_ROLE_R_CAUSAL_CLOUD.md` | `52162cc5fb9ebe48d6e88026a0bbbc81f83d2fc536fa9146dfbe1c8ba31805f0` | updated for 269 prompts; cut at "## Notes for the lead" |
| scratchpad `place_causal_cloud_r.py` | `b257fdbb0fa0667fc64055feec4cf9010dce5ece85dc3bbd413fbcab6b15e0bf` | the place script, not run (pins the draft, the start file, the subset and manifest digests) |
| scratchpad `start_r_causal_cloud.cmd` | `17e9f3dfae48e1c53897e075a6b02d8d9f3fe6eb6182d141e48513be6082535d` (3,166 bytes, 22 CRLF lines, no lone LF) | written by `make_r_causal_cloud_start.py` from the draft's section 7 |

Scratchpad = `<USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad`.
If the draft is edited, re-pin `DRAFT_SHA` in the place script; if section 7 is edited, re-run
`make_r_causal_cloud_start.py` and re-pin `START_SHA`.

## 1. Facts read (3 Dec 00:44 to 00:56)

| What | Value | Source |
|---|---|---|
| Subset file | `_xfer\B_to_R\causal_cloud_b1_subset.json`, SHA-256 `725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02`, 1,374,048 bytes | hashed only; equals B_SIZES_CAUSAL.json `prompts_files_sha256` and the manifest's subset digest |
| Subset manifest | `_xfer\B_to_R\CAUSAL_CLOUD_SUBSET_MANIFEST.json`, SHA-256 `01a451ea6065c18c262ee6952d753ff93af65a4cc2f516dd51be4c0d1d60d4ce`, 374 bytes, `prompt_count` 269 | hashed; only `prompt_count` and the subset digest compared |
| Counts | CLadder 144, Corr2Cause 125 (no child class) | BCAUSAL_DONE.json 00:42, B_SIZES_CAUSAL.json |
| Runner | `benchmark/baselines/causal_probe_cloud.py` 503baa0c..., byte-equal at 7b3f0357 and at the lead tip f5df0867; no count is pinned in the runner or its declaration (no "294" in either) | git |
| Plan section 9 | all 35 rows hold at 7b3f0357, 7eef5b61, 4e60ecce and f5df0867 | LF digests by `git show` |
| Bundle ref | `refs/heads/xfer/causal-cloud-7b3f0357` does NOT exist yet (only `xfer/causal-cloud-e0f72699`) | `git branch -a` |
| API store at 00:49 | spent 97.44, open caps 2.00 (one open intent `gen-api1-v2-c101729b5b77`), nothing unappended | `cloud_reference_spend.py status` |
| Placement folder | `_xfer\lead_to_R\causal_beta\` does not exist (good: exclusive create) | existence only |
| Role R folder | `shimmer-roles\R` exists, but `ROLE_R.md`, `role_settings_R.json`, `handback\` and `code\` do NOT | existence only |
| Transfer folders | `_xfer\R_to_C` exists; `_xfer\R_to_lead_dev` does NOT | existence only |
| Earlier role R start | none in `docs/loop/private/role_starts` (role R has never been started) | grep |

Forecast: parts of 74, 74, 74 and 47 prompts; worst case 269 x 0.060 = 16.14 USD (each part at most 4.44, under its
4.99 cap at the runner's 90 percent rule); expected about 3.2 USD. The 750 USD Lambda limit is not touched.

## 2. Before placing (lead, main checkout M = <USER_HOME>\local\shimmer-deployment)

1. Role V's check of role B's sample is clean (the draft's header condition). Not found in the records read: confirm
   or record why it is not needed.
2. Commit the updated draft and this file (one `git add` per call, staged diff scanned for key patterns). The place
   script pins the draft by its bytes, not by a commit.
3. Role R's rules and settings: write `<USER_HOME>\local\shimmer-roles\R\ROLE_R.md` (from
   `docs/loop/stages/CAUSAL_PROBE_ROLE_R.md` sections 4 and 5 plus the never-do list of the request) and
   `role_settings_R.json` (role S's `role_settings_S.json` as the model; allow `git bundle verify`, `git fetch`,
   `git rev-parse`, `git worktree add --detach`, `git init`, `certutil -hashfile`,
   `py -3.12 -I benchmark/baselines/causal_probe_cloud.py run ...` and the `load_prompts` count line; deny reads of
   `_xfer\B_to_C`, any key file and the main checkout). Create `<USER_HOME>\local\shimmer-roles\_xfer\R_to_lead_dev`.
4. The bundle, in a new lead folder `M\external\s05\CAUSAL_CLOUD_R\`:
   ```
   git -C M branch xfer/causal-cloud-7b3f0357 7b3f035798b668a01f1c2929fb483d7729b40f87
   git -C M bundle create M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle refs/heads/xfer/causal-cloud-7b3f0357
   git -C M bundle verify M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle
   git -C M bundle list-heads M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle
   certutil -hashfile M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle SHA256
   ```
   `list-heads` must print exactly `7b3f035798b668a01f1c2929fb483d7729b40f87 refs/heads/xfer/causal-cloud-7b3f0357`.
   Push the branch to backup-private with `tools/loop/backup_private.py` at the next backup (BACKUP-A), never to origin.
5. The approval, in `docs/loop/private/FOR_SECKIN.md` (time from Get-Date in the same command), once in the file:
   ```
   ## <YYYY-MM-DD HH:MM> +0300: ONAY causal cloud read (CLadder 144 + Corr2Cause 125, 269 prompts, 4 parts x cap 4.99)
   Onay: kural 4, D-1216 (<HH:MM>)
   ```
   Then the copy `M\external\s05\CAUSAL_CLOUD_R\for_seckin_copy.md` holding exactly those two lines.
   The text before the first line's colon-space is the date and time; `--seckin-approved` below is the text after it.
6. The total, read just before the intents (store reading, no write):
   ```
   py -3.12 -X utf8 tools/loop/cloud_reference_spend.py status
   ```
   T = spent_usd + running_caps_usd + 20.00, rounded to cents, at most 160.00. At 00:49: 97.44 + 2.00 + 20.00 = 119.44.
7. The four intents, one after another, from M (each prints one JSON line; keep each line unchanged):
   ```
   py -3.12 -X utf8 benchmark/baselines/causal_probe_cloud.py open-role-r --cap-usd 4.99 --total-usd T --seckin-approved "ONAY causal cloud read (CLadder 144 + Corr2Cause 125, 269 prompts, 4 parts x cap 4.99)" --run-folder cloud_causal_subset
   ```
   four times (part 1 prints `chain_run_ids_before` [], part 2 part 1's id, and so on). Write
   `M\external\s05\CAUSAL_CLOUD_R\R_PARTS.json` as `{"parts": [<line 1>, <line 2>, <line 3>, <line 4>]}`.
   A refusal (approval not found, cap above T less the store's spend and open caps, API room) stops here; nothing is
   spent by an intent.

## 3. Place (unpaid, writes into _xfer and role_starts only)

```
py -3.12 -I <USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad\place_causal_cloud_r.py --total-usd T --dry-run
py -3.12 -I <USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad\place_causal_cloud_r.py --total-usd T
```

The script refuses unless: T is at most 160 and the store's spent plus open caps equals T - 20.00 + 19.96 (the four
intents open with this T); no handed-back file is unappended; the subset file and manifest have the digests above and
`prompt_count` 269; the bundle verifies and holds exactly the one ref at 7b3f0357; R_PARTS.json has four parts with
role-c ids, caps and budget left 4.99, run folder `cloud_causal_subset`, the chain in order, the 269 heading, and
each id is an open intent; the copy is that heading and exactly one `Onay: kural 4, D-1216 (...)` line, no "Seckin:
evet"; the draft is the pinned one and the live request holds no placeholder or environment prefix; the start file
is the pinned 22 CRLF lines; `ROLE_R.md`, `role_settings_R.json`, `R_to_lead_dev` and `R_to_C` exist; the
`causal_beta` folder and the start file do not exist yet. It then writes (exclusive) into
`<USER_HOME>\local\shimmer-roles\_xfer\lead_to_R\causal_beta\`: the request (written and answer_by from the clock,
answer_by = written + 120 minutes, bundle bytes and SHA-256 and T filled), the bundle, R_PARTS.json and
for_seckin_copy.md, and `start_r_causal_cloud.cmd` into `docs\loop\private\role_starts\`. It prints only digests
and times. Record them in DECISIONS with the intents' ids.

## 4. Start (lead, through the role starter only)

```
py -3.12 -X utf8 tools/loop/role_starter.py status
```
At most two role sessions at once. Add `start_r_causal_cloud.cmd` to
`docs/loop/private/role_starts/ALLOWED_STARTS.json` as its own list entry (the first entry is one long joined string
that `role_starter.allowed` cannot match by name).
```
py -3.12 -X utf8 tools/loop/role_start_check.py docs/loop/private/role_starts/start_r_causal_cloud.cmd
py -3.12 -X utf8 tools/loop/role_starter.py start start_r_causal_cloud.cmd
py -3.12 -X utf8 tools/loop/promise_watch.py add ...   (RCAUSAL_CLOUD_DONE.json by the answer_by time)
```
Expect role_start_check PASS; a FAIL is fixed in the names or role R's settings, never in the request's commands.
The FOR_SECKIN line the starter prints is added.

## 5. After role R's DONE

1. Read `_handoff\RCAUSAL_CLOUD_DONE.json` (status, per part answered, of, spent) and the copy of `cloud_pass.json`
   in `_xfer\R_to_lead_dev` (counts, cost, resolved model id, run ids). No reply, prompt or audit file is opened.
2. Close the intents at once (every lead paid run refuses until then):
   ```
   py -3.12 -X utf8 tools/loop/cloud_reference_spend.py append-handed-back docs\loop\private\cloud_reference_handed_back\causal_spend_part<k>.jsonl
   ```
   for k = 1 to 4, after copying each file from `_xfer\R_to_lead_dev`. A part that never ran stays held and counted
   until recorded.
3. Result line in DECISIONS (answered of 269 per part and in all, USD, model id); the pass folder goes to role C
   unread (`_xfer\R_to_C\`), scored once with the local arms' scoring or on its own as the beta prereg (c) says.

## 6. Values not found

- Role V's sample check result for this phase 2 (draft header condition).
- `ROLE_R.md` and `role_settings_R.json` in `shimmer-roles\R` (missing; step 2.3).
- The bundle (not built; branch `xfer/causal-cloud-7b3f0357` absent), hence its size and SHA-256.
- T, the four role run ids and the approval time: made at placement.
- The deprecations page reading: taken by role R on the day (request step 1.4).
