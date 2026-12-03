# Request to role B: stage the causal probe's fields prompts for the light path (Shimmer pass)

written: (set from the clock at placement)
answer_by: (set from the clock at placement: written plus 45 minutes)

Written 3 December 2026 under D-1247 (point 8), D-1262, D-1269 and D-1271, for the causal local arms
pre-registration `docs/loop/stages/CAUSAL_LOCAL_ARMS_PREREG_20261202.md` (section 3, its slot list and the D-1247
addendum) and the lead's steps for the Shimmer pass (item O3). One session, unpaid: no model call, no API call, no
embedding. This is the same staging you did for the B1 pass (requests `REQUEST_ROLE_B_CAUSAL_B1_STAGE.md` and its R2),
with the fields form, a new prefix, a new output folder, and the code at the new frozen commit 35ecbe91. You hold the
prompts files from your phase 2 of the causal prompts request (CAUSAL_MANIFEST.json SHA-256
`7ef8387111a7b808ae13cdc28535cac795ad0db922e6a1424e692b2213d743ad`); the lead never opens them and never will.

Paths: R = `<USER_HOME>\local\shimmer-roles`; IN = `R\_xfer\lead_to_B\causal_shimmer_stage` (this folder);
BIN = `R\_xfer\lead_to_B\cdfresh_n41_stage` (the bundle you already verified for CDFRESH_N41_STAGE);
OUT = `R\_xfer\B_to_lead_dev\CAUSAL_SHIMMER`; HB = `R\_handoff\BCAUSAL_SHIMMER_STAGED.json`; STOPPED =
`R\_handoff\BCAUSAL_SHIMMER_STOPPED.json`. Every Python command runs as `py -3.12 -I -X utf8`. Use `git -C <folder>`;
never set GIT_DIR or any other environment variable.

A stop at any step: write STOPPED (status `stopped`, the time, the step number, one line of reason with names and
counts only, never an id or a text), then STOP. Write nothing to HB on a stop.

## What the lead placed in IN

| File | Bytes | SHA-256 |
|---|---|---|
| `causal_b1_stage.py` (the stager, unchanged since the B1 pass) | 19,451 | `449dca7c92569247ff76fe207819331bff94afbee943d80f99273ce77d2430d2` |
| `run_causal_shimmer_stage.py` (the pinned runner of step 4) | 2,440 | `ca83963ff3961469968929c908a0f54abb1e9470d0f2b8cfc8fa6759cec51aab` |
| `w01.tar.gz` (the one-document placeholder workload) | 231 | `926060bbfb974b5c82d32d4cc4f49be67c6cf118edf0393e1c4d478180914eaa` |
| `items.json` (the placeholder items file) | 45 | `783fd2f82fc843089d888243b3ce757a9126890477210c27243e20226cc9604c` |

Already in BIN (placed for CDFRESH_N41_STAGE, not placed again): `lead_31c856c3.bundle` (git bundle, one head, tip
`31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`), 3,933,491 bytes, SHA-256
`60700b61584547b1f7c374bfec8fd4f260c676c6ebe4e1e5f16b08e10284e343`.

## 1. Check the inputs

- Each file in IN above and the bundle in BIN: size and SHA-256 equal to the tables; a difference is a STOP.
- `R\_xfer\B_to_C\CAUSAL_MANIFEST.json` SHA-256 equals `7ef83871...` above, and these three files in
  `R\_xfer\B_to_C\` have exactly these SHA-256 values (raw bytes), equal to what your manifest records:
  `causal_cloud_b1_subset.json` `725814354c291f35bf0577fba33f5e55d6c8b1c90502b4e43a91ee3e659c8a02`;
  `causal_probe_prompts_cladder.json` `c70468d4390ce104dbef4b0c8a46e844d17e24a42171305edb0d2de0ab1c06f6`;
  `causal_probe_prompts_corr2cause.json` `c232ada9b3899c62e3595b98659e18ac921f08cfc599673f2a3fc6a5b191507d`.
- OUT, HB and STOPPED do not exist yet; if any exists, STOP.

## 2. Code tree at the Shimmer pass commit (35ecbe91)

The stager needs the code tree at 35ecbe91 (its `tools/loop/light_run.py` carries the bound reader the stager uses
with `--commit`). In your code store, the one behind `B\code_n41_stage\` (your CDFRESH_N41_STAGE worktree, which
holds `refs/remotes/lead/n41-31c856c3`), in order:

- `git -C B\code_n41_stage bundle verify BIN\lead_31c856c3.bundle`; a non-zero exit is a STOP;
- `git -C B\code_n41_stage rev-parse refs/remotes/lead/n41-31c856c3` prints
  `31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`. If that ref is missing, fetch it first with
  `git -C B\code_n41_stage bundle list-heads BIN\lead_31c856c3.bundle` (exactly one head) and
  `git -C B\code_n41_stage fetch BIN\lead_31c856c3.bundle <head>:refs/remotes/lead/n41-31c856c3`; any other value
  is a STOP;
- `git -C B\code_n41_stage merge-base --is-ancestor 35ecbe911bae93f576e1f5553f4d3343c1e661e1 31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`
  exits 0, and `git -C B\code_n41_stage rev-parse 35ecbe91^{tree}` prints `675214f47bed30eaea8a673b513b2bf21e244320`;
  else STOP;
- a detached worktree of 35ecbe911bae93f576e1f5553f4d3343c1e661e1 as `B\code_causal_shimmer\` (a new folder:
  `git -C B\code_n41_stage worktree add --detach <USER_HOME>\local\shimmer-roles\B\code_causal_shimmer 35ecbe911bae93f576e1f5553f4d3343c1e661e1`;
  if the folder exists from an earlier start, its HEAD must be that commit and `git status --porcelain` empty, else
  STOP);
- `git -C B\code_n41_stage rev-parse 35ecbe91:<path>` gives these blobs, else STOP:
  `tools/loop/light_run.py` `86503c4be27c5a0bb59f1382efed74271bee9e5e`,
  `benchmark/baselines/causal_probe.py` `5f988c4ee4b239b91b31d06196b67103a24a25f0`,
  `benchmark/baselines/replay_prompts.py` `466a8638fee0b9f2e6d3a43867adf08f2acb0b80`.

Change no other ref; touch nothing in your other code trees (`B\code_n41_stage\`, `B\code_n41_read\`,
`B\code_causal\`, `B\code_causal_b1\` stay as they are).

## 3. Copy the stager into your own folder

Copy `IN\causal_b1_stage.py` to `B\work\causal_shimmer_stage\causal_b1_stage.py` (a new folder) and check its SHA-256
is still `449dca7c...` (the runner checks it too, and the stager records its own digest in the hand-back). Do not edit
it. Leave `B\work\causal_b1_stage\` as it is.

## 4. Run the stager (form fields) through the runner

Your settings keep the full prompt files out of your session, and a command line that names them is refused too (the
B1 staging's first session stopped there; that refusal is by design). So step 4 is one runner: `IN\run_causal_shimmer_stage.py`
holds the stager's arguments (the subset and the two full files with their digests, expected count 269 and sets
cladder=144,corr2cause=125, staged folder `OUT\staged`, passes file `OUT\passes_causal_shimmer.json`, form `fields`,
machines 2, parts 3, prefix `cs1`, commit `35ecbe911bae93f576e1f5553f4d3343c1e661e1`, hand-back HB, and the
workload and items files in IN). It checks the stager's SHA-256 and runs it in the same process. Python reads the
prompt files; you see only the stager's one-line output.

1. The SHA-256 of `IN\run_causal_shimmer_stage.py` is `ca83963ff3961469968929c908a0f54abb1e9470d0f2b8cfc8fa6759cec51aab`
   (step 1 checked it; check again right before the run). Any other value: STOPPED with "runner pin", then STOP.
2. One command (one line), from `B\`:

```
py -3.12 -I -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\causal_shimmer_stage\run_causal_shimmer_stage.py
```

Do not open, print or edit the runner beyond its SHA-256. Do not pass any argument.

With `--commit`, the stager reads the staged folder with 35ecbe91's own reader (light_run's bound reader, in a
temporary folder it removes itself), as the run will. Exit 2 prints `refused: <reason>`: that is a STOP; copy the
reason line into STOPPED and change nothing (no rerun, no edit of any file, no flag changed). Do not delete a partly
written OUT; say in STOPPED that it exists.

Exit 0 prints one line: six items `cs1_m1a`, `cs1_m1b`, `cs1_m1c`, `cs1_m2a`, `cs1_m2b`, `cs1_m2c` with their prompt
counts, the machine counts per set, the passes file's SHA-256 and staged_digests.json's SHA-256. Check:

- the six prompt counts sum to 269 (one fields prompt per question; expected m1 45, 45, 45 and m2 45, 45, 44, as in
  the B1 staging; the real counts are what the stager prints);
- the passes SHA-256 is `20975088bdb334303d3a67f77ccfa04383782cb71a76067f44d7d464fb5894c2` (the same passes content
  as the B1 pass, written the same way);
- HB exists, its `form` is `fields`, its `staged_digests_sha256` equals the SHA-256 of
  `OUT\staged\staged_digests.json`, its `stager_sha256` is `449dca7c...`, its `subset_sha256` is `725814...`;
- `OUT\staged\staged_digests.json` has `form` `fields` and `commit_reader`
  `35ecbe911bae93f576e1f5553f4d3343c1e661e1` (read these two fields only).

Any check failing: STOPPED with the check's name, then STOP. HB stays as the stager wrote it.

## 5. What goes where

| Place | Files |
|---|---|
| `OUT\staged\` | the six item folders (`<id>\workload\`, `<id>\b1\items.json`, `<id>\b1\replay_prompts.json`) and `staged_digests.json`, as the stager wrote them |
| `OUT\` | `passes_causal_shimmer.json` (as the stager wrote it) |
| `R\_handoff\` | HB (written by the stager), or STOPPED on a stop |
| `B\` | the new worktree `code_causal_shimmer\` and `work\causal_shimmer_stage\` |

The prompts files under OUT are for the lead's rented run, which reads them unopened; the lead reads only HB, the
staged_digests.json digest and the item list that light_run computes (counts and digests).

## 6. What must never come back to the lead

No prompt text, no item input, no source id or opaque-id map, no answer key, no label, no reply, no field value of
any record, in HB, STOPPED or any message. Counts and digests only.

## 7. What role B never does

No generation call, no reply read, no embedding, no edit of the stager, the runner or any prompts file, no change to
the counts, seed, order or rules, nothing written in the repository, no ALLOWED_STARTS.json, no deletion (leave every
earlier work file, such as `B\work\check1.py`, as it is). When HB is written and checked, STOP.

## Notes for the lead

(Cut at placement; role B never sees this section.)

- Built 3 Dec 2026 by a lead helper from `REQUEST_ROLE_B_CAUSAL_B1_STAGE.md` and its R2 (D-1271), for item O3 of
  `CAUSAL_SHIMMER_PASS_STEPS_20261203.md`. Changes: `--form fields`, `--prefix cs1`, `--commit 35ecbe91...`, OUT
  `CAUSAL_SHIMMER`, HB `BCAUSAL_SHIMMER_STAGED.json`, code tree `B\code_causal_shimmer` at 35ecbe91 from the
  already-delivered `lead_31c856c3.bundle` (no new bundle; 35ecbe91 is its ancestor, tree 675214f4 checked in M),
  step 4 by the pinned runner in one session (no first session that stops).
- Runner, place script and start file: scratchpad `cs_stage\` (run_causal_shimmer_stage.py ca83963f, 2,440 bytes, LF).
  The place script copies the stager from `external\s05\CAUSAL_B1\` and w01.tar.gz and items.json from
  `external\s05\NEG_DEV22_B1\inputs\` (the same sources as the B1 staging's place script), the start file to
  role_starts; the lead adds it to ALLOWED_STARTS.json, runs role_start_check and starts it with role_starter.py.
- The passes file is the same PASSES constant, written by Path.write_text on Windows (CRLF): 20975088..., the B1
  pass's value. Copy OUT\passes_causal_shimmer.json to the launch folder unchanged.
- The bound reader runs `git` in the worktree (light_run ROOT = the code tree) for code_package(35ecbe91); the
  worktree shares the code store's objects, so this needs no extra fetch.
- After HB: the launch steps' dry checks with ST = OUT\staged (O9).
