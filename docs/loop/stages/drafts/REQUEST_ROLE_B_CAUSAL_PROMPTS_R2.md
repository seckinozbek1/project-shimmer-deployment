# Request to role B: the causal probe's prompts files for the beta cloud reference column (R2, re-placement)

written: (set from the clock at placement)
answer_by: (set from the clock at placement: written plus 60 minutes, for phase 1)

Revision R2 of `docs/loop/stages/drafts/REQUEST_ROLE_B_CAUSAL_PROMPTS.md` (13:06 version, 7070bb8c), written 2 December
2026 under D-1166, D-1219 item 4 and D-1224 after the lead's rented leakage job `causal-leak2-20261202` ended done
(22:19 +0300). This file REPLACES the request placed on 30 November in `_xfer\lead_to_B\causal_beta\`
(`REQUEST_ROLE_B_CAUSAL_PROMPTS.md`, from 6daddd31): do not carry that file out, and do not delete it. Unpaid for role
B: no model call, no API call, no embedding in B's session.

The work has two phases, each its own session started by its own start file:

- **Phase 1** (steps 0 to 4a): code store, downloads, checks, population counts, the seal. Ends with
  `_handoff\BCAUSAL_SEALED.json`, then STOP.
- **Phase 2** (steps 4c to 9): after the lead's rented launch ran your pinned check on the sealed inputs and put the
  results in `_xfer\lead_to_B\causal_leakage\`. Ends with `_handoff\BCAUSAL_DONE.json`, then STOP.

Which phase you are in: if `_handoff\BCAUSAL_SEALED.json` does not exist, phase 1. If it exists and both
`_xfer\lead_to_B\causal_leakage\roleb_results.tar.gz` and `_xfer\lead_to_B\causal_leakage\RESULTS_SHA256.txt` exist,
phase 2. Any other state (for example the seal file exists but the results do not): STOP and write the state, names
only, in `_handoff\BCAUSAL_DONE.json` with status `stopped`.

Registration: `docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md` on lane/causal-beta, commit
`c5c18f936e8bdec04f050bb3211b55574a324f8b`, file SHA-256 (LF)
`56d9897d49817c3057f3b55c06ead74e13ff9577d19bbe349bdfc5248e624e4a`. Read it from the fetched commit (step 0),
then `docs/loop/stages/CAUSAL_PROBE_PLAN.md` and `docs/loop/stages/CAUSAL_PROBE_ROLE_B.md` at the same commit.
Where the registration and ROLE_B differ, the registration wins on exactly these points: Corr2Cause reads the
DEVELOPMENT split, not the test split; the sealing of local bundles (ROLE_B section 8) is not part of this
request; the 294-question cloud subset file is added. Where ROLE_B section 4 or `CAUSAL_PROBE_LEAKAGE.md` section 4
say the leakage check runs in your session on the laptop, this request wins (D-1166: it runs on a rented machine,
step 4). Where the registration and the plan differ elsewhere, stop and report the difference.

Answer-by: phase 1 by the `answer_by` line above (forecast about 40 minutes of session plus downloads of about
108 MB). Phase 2 by 60 minutes after the time on the second line of `RESULTS_SHA256.txt` (forecast about 40
minutes). A stop at any step is reported at once in `_handoff\BCAUSAL_DONE.json` (status `stopped`, the step name,
counts only).

## B_INPUTS.json (the lead wrote it beside this request; read it first)

`_xfer\lead_to_B\causal_beta_r2\B_INPUTS.json` holds these values. Check that every key below is present with
exactly this value; a missing or different value is a STOP.

| Field | Value | Source |
|---|---|---|
| `frozen_commit` | `c5c18f936e8bdec04f050bb3211b55574a324f8b` (branch `lane/causal-beta`) | registration header |
| `bundle` | `..\causal_beta\shimmer_causal_beta.bundle`, 12,660,460 bytes, SHA-256 `a01ed4a22db41d4e881647ae68b03d004afb26c533d5003e3522af2af14faa5c` | step 0 |
| `max_context` | `32768` | D-078 item 8 (the main reading agent's context 32768, allowance 2048); equal to the pinned base model's `max_position_embeddings` at revision `bdd404162d94997f390efbfa660eb3f21cbbc81d` of `config/final_models.json`, the value `bare_model.max_context()` returns |
| `output_allowance` | `2048` | registration (f), plan section 4 |
| `token_counter` | `benchmark/dryrun/token_counter.py` at the frozen commit: git blob `999186892ad04915b219f16f7808401422b3329a`, SHA-256 (LF) `108040c924a6e5a50ea7f28b63e601604232c977ef6f46f2ed09af91cb156205` | plan section 3 (the reading agent's own tokenizer, offline, pinned `base_hashes`) |
| `leakage_digest_training_sha256` | `546092a1bb0bf39d804b9eb8ff6c816319f817fa2b415ba33fb1f82518544ef1` (188,967,905 bytes, 64,439 rows, embedded on the GPU) | the lead's job `causal-leak2-20261202`, `job_report.json` |
| `leakage_digest_findver_sha256` | `040bc4c39c7c2e61ffb43ec841c8c9cbd7a26e62dd1b8653ff1e612a7fae0ccc` (107,466,213 bytes, 72,117 rows, not embedded) | same |
| `causal_b_check_sha256` | `0609249b6410c3f25ccf14b55365a65bc750fb272a22cfc7f769fac50f6528d2` (git blob `a0106645aa08a52dbf32f2c554ac86ea08e531c6`) | `tools/loop/causal_b_check.py` at the lead commit of the check launch |

The two digest files stay on the lead's persistent rented file system and never travel to you; you record their
SHA-256 values, never the files. You never run `causal_b_check.py`.

# Phase 1

## 0. Code store first (before step 1)

The verified git bundle `shimmer_causal_beta.bundle` (size 12,660,460 bytes, SHA-256
`a01ed4a22db41d4e881647ae68b03d004afb26c533d5003e3522af2af14faa5c`) sits in `_xfer\lead_to_B\causal_beta\` (the
30 November folder; it was not sent again). It holds ref `refs/heads/xfer/causal-beta-c5c18f93`
(`c5c18f936e8bdec04f050bb3211b55574a324f8b`) on prerequisites `d12da1cd72665c3a9a173caf5db809dfd646db3e` (the commit
B's code store holds from its QUICKSCORE3 session; the bundle also lists `2a090652210417f83dbd030623d9c765fcb53877`
and `e3a2d4c301d519ada25cec4c881295f095ecff70`, both ancestors of d12da1cd). In B's own code store, in order:

- check the file's size and SHA-256 against the two values above; a mismatch is a STOP;
- `git bundle verify <bundle>`; a non-zero exit is a STOP: report the exit code and do nothing else;
- `git fetch <bundle> refs/heads/xfer/causal-beta-c5c18f93:refs/remotes/lead/causal-beta`;
- `git rev-parse refs/remotes/lead/causal-beta` must print `c5c18f936e8bdec04f050bb3211b55574a324f8b`, else STOP;
- every command below reads its code from that commit: a detached worktree of it as `B\code_causal\` (a new
  folder; if it exists already from an earlier start, check that its HEAD is that commit and that `git status
  --porcelain` prints nothing, else STOP).

Then, from `B\code_causal\`: for every file in the plan's section 9 table at that commit compute the SHA-256 with
CRLF folded to LF and compare with the table (ROLE_B section 0); a difference or a missing file is a STOP before any
download. Compare the registration's section (e) git blob ids too (`git rev-parse <commit>:<path>`), and the
token counter's blob and SHA-256 against `B_INPUTS.json`. Change no other ref. Every command runs with
`py -3.12 -I` from `B\code_causal\`.

## 1. Downloads, into B's own folder

As ROLE_B section 1, with one change for Corr2Cause: from `corr2cause_supplementary.zip` (file id 246556,
100,832,508 bytes, MD5 `ea5cabe261a73ba951a06d4dc692d59d`) open only the default (unperturbed) set's
DEVELOPMENT split file, and no other member's content. CLadder: `data/cladder-v1.zip` from github.com/causalNLP/cladder
at commit `3d2d1169b4b939a09048a6a75956c8972a93cc38` (7,168,720 bytes, git blob
`6e575fdb82e617103a60bc8ecc1a8a9ce4957d57`), member `cladder-v1-balanced.json`. Never Hugging Face, never v1.5.
Record the SHA-256 of every file read and of the two zips.

## 2. Checks before anything is drawn (stop on any failure and send the line)

ROLE_B section 2 steps 1, 3, 3a, 3b and 4 as written, with these changes for Corr2Cause:

- step 2 (the split): exactly one member of the zip whose name marks it as the default set's development
  split (the name holds `dev` or `validation` and no perturbation marker). None or several: STOP and send
  the member names only. The test and train members are listed in step 3b by name and size and never opened.
- step 3 (column names): of the development file only; `input`, `label`, `template` (and `num_variables`)
  must be present. Names only, never a value.

Send the checks' results (names, counts, licence words) in `_handoff\B_SIZES_CAUSAL.json` (section 8), never an item.

## 3. Population counts

As ROLE_B section 3. For Corr2Cause: the development file's row count and the count per `template` value (the
file's size is unknown today; this is the first time anyone sees it). Counts only, into `B_SIZES_CAUSAL.json`.

## 4. The leakage proof: seal, then wait for the sealed results (D-1166)

No embedding and no leakage command runs in B's session. ROLE_B section 4's checks run on a rented A10 in the
lead's launch, by role B's pinned check script `tools/loop/causal_b_check.py` (its SHA-256 in `B_INPUTS.json`), on
inputs B seals here. The lead never opens them; only their digests reach the lead.

4a. Seal. In B's own folder, with a short script outside the repository, `B\work\seal_leakage_inputs.py` (record
its SHA-256), using the Python standard library only (`tarfile`, `hashlib`, `json`):

- `roleb_sealed.tar.gz`: a gzip tar whose members are FLAT file names (no folder, no link): the CLadder release
  file `cladder-v1-balanced.json`, the Corr2Cause development file under its own member name, and, if B digests
  sets of its own under ROLE_B section 4 item 1, their row files. Nothing else.
- `roleb_seal.json`, exactly these keys (the check refuses any other form):
  `{"schema": "causal-b-seal-v1", "archive_sha256": <SHA-256 of roleb_sealed.tar.gz>,
    "members": {<member>: <SHA-256>, ...}, "b_mixes": [[<mix name>, <member>], ...] (empty when B digests no set of its own),
    "checks": [{"set": "cladder", "input": "cladder-v1-balanced.json"}, {"set": "corr2cause", "input": <member>}]}`
- Check before handing over: the archive reopens with the same member set and every member's SHA-256 equals the
  seal; no member name looks like a key or credential.
- Put both files in `_xfer\B_to_seals\causal_leakage\` (create the folder; it does not exist yet). Write
  `B\work\CAUSAL_PHASE1.json` in your own folder (everything phase 2 needs to re-check: the worktree path and
  commit, every downloaded file's SHA-256, the development member's name, the two scripts' SHA-256) and
  `_handoff\BCAUSAL_SEALED.json` (status word `sealed`, time, the archive's SHA-256 and byte size, the member count;
  digests and counts only). Then STOP this session.

4b. The lead's rented launch (not B): a reuse-mode launch of the lead's leakage job runs your pinned check per
seal check: `leakage` against the lead's training digest (SHA-256 above) with `--embed --embed-device gpu`, against
B's own digest when `b_mixes` is not empty (made first with `leakage-digest --embed --embed-device gpu`), and
against the FinDVer reports digest (SHA-256 above) without `--embed`. Both sides embed on the same A10 GPU with the
declared model (D-400 holds; the lead's training digest was embedded on an A10 GPU too). The launch refuses unless
both digest files on the file system have exactly the SHA-256 values in `B_INPUTS.json`. The results come back as
`roleb_results.tar.gz` (each check's output JSON, the commands' stdout, `MANIFEST.json` with every file's SHA-256 and
the exit codes); the lead copies it unopened to `_xfer\lead_to_B\causal_leakage\` and writes
`_xfer\lead_to_B\causal_leakage\RESULTS_SHA256.txt` (line 1: the archive's SHA-256; line 2: the time written).

# Phase 2

## 4c. Read the sealed results

Check `B\code_causal\` (HEAD the frozen commit, clean) and every file recorded in `B\work\CAUSAL_PHASE1.json`
against its SHA-256; a difference is a STOP. Check the archive's SHA-256 against line 1 of `RESULTS_SHA256.txt`,
reopen it, check every file against its `MANIFEST.json` and that every exit code is 0 (else STOP and report the
codes), and that each check's output names the digest SHA-256 values of `B_INPUTS.json` where it records them.
Then apply ROLE_B section 4 item 3 as written: the flagged documents of all outputs excluded from the draws and
builds (`draw --exclude`, one file merging the lists), more than 5 percent of a set flagged stops that set. The
outputs (counts and source ids only) go to `_xfer\B_to_lead_dev\counts\` (for the vekil audit; the lead reads
only the counts in `B_SIZES_CAUSAL.json`). Then continue at step 5.

## 5. The draws

    benchmark/adapters/cladder/adapter.py draw --input cladder-v1-balanced.json --exclude cladder_excluded.json --out cladder_sample.json
    benchmark/adapters/corr2cause/adapter.py draw --input <development file> --exclude corr2cause_excluded.json --out corr2cause_sample.json

Expected: CLadder 432 (144 per rung), Corr2Cause 300 (50 per class), or fewer in a short class (counted).
Seed `20261108`, no other seed, no other rule.

## 5b. The cloud sub-draw (registration section (b))

In B's own folder, with a short script outside the repository, `B\work\make_cloud_subset.py` (record its SHA-256):

1. Per stratum of the two sample files (CLadder `<rung>:<query type>`, Corr2Cause `template`), the drawn source
   ids sorted as strings, `random.Random("20261108:cloud:" + stratum).sample(ids, k)`, then sorted. k: CLadder
   rungs 1 and 2, 16 per query type; rung 3, 12 per query type; a short type's shortfall goes to the rung's other
   types by `compare.allocate` (the plan's section 2.1 rule). Corr2Cause 25 per class; a class with fewer gives
   all of them, no top-up. Expected 144 + 150 = 294 questions.
2. Write `cloud_subset_sample.json` (per stratum: the chosen source ids and counts), kept in B's folder and sent
   to `_xfer\B_to_C\` and `_xfer\B_to_V\` only.

## 6. The builds

    benchmark/adapters/cladder/adapter.py build --input cladder-v1-balanced.json --side holdout --sample cladder_sample.json --max-context 32768 --output-allowance 2048 --token-counter benchmark/dryrun/token_counter.py --out cladder_probe
    benchmark/adapters/corr2cause/adapter.py build --input <development file> --side holdout --sample corr2cause_sample.json --max-context 32768 --output-allowance 2048 --token-counter benchmark/dryrun/token_counter.py --out corr2cause_probe

The token counter loads the pinned tokenizer offline (`local_files_only`) and checks its files against
`base_hashes`; a refusal (`CounterRefused`) is a STOP with its one-line reason, never a fetch. Build twice and
compare byte for byte. Record the number of documents cut by the context limit per set (expected 0; counts only).

## 7. The prompts files and the cloud subset file

    benchmark/baselines/causal_probe.py build --bundles cladder_probe --out causal_probe_prompts_cladder.json
    benchmark/baselines/causal_probe.py build --bundles corr2cause_probe --out causal_probe_prompts_corr2cause.json

Then the cloud subset file, `causal_cloud_b1_subset.json`, by a second short script outside the repository,
`B\work\filter_cloud_subset.py` (record its SHA-256): from the two full files' `config`, `b1_prompt`,
`engine_sha256` and the other header fields kept as they are, keep only the prompts whose `arm` is `b1` and
whose item is in `cloud_subset_sample.json` (mapped to the build's opaque item ids by `items.json`), keep only
those items in `items`, set `prompt_count`, and write the prompts in this order: alternate one CLadder prompt and
one Corr2Cause prompt, cycling each set's strata in the registration's order (CLadder: 1:correlation,
1:marginal, 1:exp_away, 2:ate, 2:backadj, 2:collider_bias, 3:ett, 3:nde, 3:nie, 3:det-counterfactual;
Corr2Cause: parent, child, non-parent ancestor, non-child descendant, has_confounder, has_collider) and taking
each stratum's next item; the 6 Corr2Cause prompts left after the 144 alternations close the file. Check that
the file loads: `py -3.12 -I -c "import sys; sys.path.insert(0,'benchmark/baselines'); import causal_probe; print(len(causal_probe.load_prompts(sys.argv[1])))" causal_cloud_b1_subset.json`
prints 294 (or the count in your sample file), that every `max_new_tokens` is 2048, and that no prompt holds
the fields arm.

**Record, before any reply exists anywhere:** the SHA-256 of `causal_probe_prompts_cladder.json`,
`causal_probe_prompts_corr2cause.json`, `causal_cloud_b1_subset.json` and of the four scripts
(`seal_leakage_inputs.py`, `make_cloud_subset.py`, `filter_cloud_subset.py`, and any other you wrote), in your
manifest `CAUSAL_MANIFEST.json` (with the frozen commit, every digest of step 0, the `B_INPUTS.json` values
including both leakage digest SHA-256 values and `causal_b_check_sha256`, the results archive's SHA-256, the
sources, sizes and checksums, the licence words read, the field names, each sample file's SHA-256, each build's
`items.json` and `parts.json` SHA-256). Nothing is sealed into a bundle here: the local arms' sealing is a later
request.

## 8. What goes where

| Folder | Files |
|---|---|
| `_xfer\B_to_R\` | `causal_cloud_b1_subset.json`, `CAUSAL_CLOUD_SUBSET_MANIFEST.json` (its SHA-256, the two subset scripts' SHA-256, prompt count, the commit); nothing else |
| `_xfer\B_to_C\` | each build folder with its `answer_key.json` files, `items.json`, `parts.json`; the two full prompts files; the subset file; the two sample files and `cloud_subset_sample.json`; `CAUSAL_MANIFEST.json` |
| `_xfer\B_to_V\` | per set the pinned source's identity, the sample file, `items.json` and `parts.json` digests and the prompts files' digests, for V's check (ROLE_B section 10) |
| `_xfer\B_to_lead_dev\counts\` | the leakage outputs of step 4c (counts and source ids only, for the vekil audit) |
| `_xfer\B_to_seals\causal_leakage\` | `roleb_sealed.tar.gz` and `roleb_seal.json` (step 4a); the lead copies them unopened to the rented launch |
| `_handoff\` | `BCAUSAL_SEALED.json` (phase 1: status, time, archive SHA-256 and size, member count), `BCAUSAL_DONE.json` (phase 2 or a stop: status word, time, step name on a stop), the heartbeat, `B_SIZES_CAUSAL.json` (items per set and per stratum, record counts, the sub-draw counts, the leakage counts, the cut counts, the three prompts files' SHA-256; counts and digests only) |

## 9. What must never come back to the lead

No answer key, no label, no item text, no premise, hypothesis, question or given information, no prompt text,
no reply, no source id or opaque-id map (source ids go only to the leakage counts folder of step 4c and to C and V),
no `answer_key.json`, no field value of any record. The lead reads `BCAUSAL_SEALED.json`, `BCAUSAL_DONE.json`,
`B_SIZES_CAUSAL.json` and digests only. Role V checks the sample against the pinned sources before role R is told
to start (ROLE_B section 10; findings to `_xfer\V_to_B\`).

## 10. What role B never does

No generation call, no read of a reply, no embedding, no change to the registration's sizes, seed or rules, no
test or train member opened, no Hugging Face file, nothing written in the repository, no ALLOWED_STARTS.json, no
deletion. Report counts and digests only, then STOP.

## Notes for the lead

(Cut at placement; role B never sees this section.)

- Values checked 2 December 22:25 +0300 at lead tip 4d7eb152: every file role B runs (the two adapters,
  `adapters/common/*`, `causal_probe.py`, `causal_probe_prompt.json`, `b1_prompt.json`, `bare_model.py`,
  `causal_engine.py`, `benchmark/dryrun/token_counter.py`, `config/final_models.json`) has the same git blob at
  c5c18f93 and at the tip, so the 30 November bundle stays the code store; no new bundle. The four section 9 rows
  that moved since (`scripts/pipeline.py`, `causal_probe_cloud.py`, `causal_probe_cloud_budget.json`,
  `cloud_reference.py`) are not run by role B.
- `causal_b_check.py` is byte-equal from 7070bb8c through 64a472a1 to 4d7eb152 (SHA-256 0609249b...). If the
  check launch is bound to a commit where it differs, rewrite `B_INPUTS.json` before phase 2 and say so in
  RESULTS_SHA256.txt's folder.
- Steps: CAUSAL_PROMPTS_REPLACE_STEPS_20261202.md in this folder.
