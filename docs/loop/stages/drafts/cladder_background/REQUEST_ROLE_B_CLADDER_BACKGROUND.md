# Request to role B: CLadder with background (D-1339): metadata, leakage review, bundles, leakage inputs

written: (set from the clock at placement)
answer_by: (set from the clock at placement: written plus 75 minutes, for phase 1)

Written 3 December 2026 by a lead helper under D-1339 (Seckin 18:49: the dataset's background sentence goes into
every CLadder document; first a leakage review, then new fingerprints and the leakage proof, then every arm run
again on the same items under the new version label "CLadder with background"). Unpaid for role B: no model call,
no API call, no embedding in B's session. Hand back counts and digests only. Every item text, sentence, model id and
answer stays in B's own folder.

The work has two phases, each its own session started by its own start file:

- **Phase 1** (steps 0 to 4): code store, the metadata file, the leakage review, the derived input, the bundles, the
  seal. Ends with `_handoff\BCLADDER_BG_SEALED.json` (or `_handoff\BCLADDER_BG_DONE.json` with status `stopped`),
  then STOP.
- **Phase 2** (step 5): after the lead's rented launch ran your pinned check on the sealed input and put the results
  in `_xfer\lead_to_B\cladder_background_leakage\`. Ends with `_handoff\BCLADDER_BG_DONE.json`, then STOP.

Which phase you are in: if `_handoff\BCLADDER_BG_SEALED.json` does not exist, phase 1. If it exists and both
`_xfer\lead_to_B\cladder_background_leakage\roleb_results.tar.gz` and
`_xfer\lead_to_B\cladder_background_leakage\RESULTS_SHA256.txt` exist, phase 2. Any other state: STOP and write the
state, names only, in `_handoff\BCLADDER_BG_DONE.json` with status `stopped`.

Rules you work under: `ROLE_B_GATE.md` in your folder; the causal probe's role B rules
(`docs/loop/stages/CAUSAL_PROBE_ROLE_B.md`) and the R2 request you carried out on 2 and 3 December
(`_xfer\lead_to_B\causal_beta_r2\REQUEST_ROLE_B_CAUSAL_PROMPTS_R2.md`) for everything this request does not change.
You may read the answer key (the release's `answer` field and `meta`) under those rules; the lead never does.

## B_INPUTS.json (the lead wrote it beside this request; read it first)

`_xfer\lead_to_B\cladder_background\B_INPUTS.json` holds these keys. A missing or different value is a STOP.

| Field | Value | Source |
|---|---|---|
| `code_commit` | (filled at placement: the lead helper's commit holding `background.py`) | `git rev-parse` at placement |
| `bundle` | `shimmer_cladder_bg.bundle` in this folder, its byte size and SHA-256 (filled at placement) | `git bundle create`, then `git bundle verify` |
| `bundle_ref` | `refs/heads/xfer/cladder-bg-<first 8 of code_commit>` | placement |
| `bundle_prerequisite` | `c5c18f936e8bdec04f050bb3211b55574a324f8b` (the commit your code store already holds from R2) | R2 B_INPUTS `frozen_commit` |
| `background_py_sha256` | `16c9f69f90a4ea679a3d05ffe46f9bdd4bf9716f7a253552dc9dffa154763151` (LF) | `benchmark/adapters/cladder/background.py` |
| `cladder_adapter_sha256` | `31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d` | the plan's section 9 freeze table, unchanged |
| `causal_b_check_sha256` | `0609249b6410c3f25ccf14b55365a65bc750fb272a22cfc7f769fac50f6528d2` | unchanged since R2 |
| `leakage_digest_training_sha256` | `546092a1bb0bf39d804b9eb8ff6c816319f817fa2b415ba33fb1f82518544ef1` | `causal-leak2-20261202`, unchanged |
| `leakage_digest_findver_sha256` | `040bc4c39c7c2e61ffb43ec841c8c9cbd7a26e62dd1b8653ff1e612a7fae0ccc` | same |
| `max_context`, `output_allowance`, `token_counter` | `32768`, `2048`, `benchmark/dryrun/token_counter.py` | as in R2 |

# Phase 1

## 0. Code store

In B's own code store, in this order (every path quoted):

    certutil -hashfile "..\_xfer\lead_to_B\cladder_background\shimmer_cladder_bg.bundle" SHA256
    git bundle verify "..\_xfer\lead_to_B\cladder_background\shimmer_cladder_bg.bundle"
    git fetch "..\_xfer\lead_to_B\cladder_background\shimmer_cladder_bg.bundle" "<bundle_ref>:refs/remotes/lead/cladder-bg"
    git rev-parse "refs/remotes/lead/cladder-bg"
    git worktree add --detach "..\code_cladder_bg" "refs/remotes/lead/cladder-bg"

- the size and SHA-256 must equal `B_INPUTS.json`; `git bundle verify` must exit 0; `git rev-parse` must print
  `code_commit`; any difference is a STOP (report the exit code or the two values, nothing else);
- if `B\code_cladder_bg\` exists already from an earlier start, check that its HEAD is `code_commit` and that
  `git -C "..\code_cladder_bg" status --porcelain` prints nothing, else STOP;
- from `B\code_cladder_bg\`, compute the SHA-256 (CRLF folded to LF) of every file in the section 9 table of
  `docs/loop/stages/CAUSAL_PROBE_PLAN.md` at that commit and compare with the table; a difference or a missing file
  is a STOP. `benchmark/adapters/cladder/adapter.py` must be `cladder_adapter_sha256` and
  `benchmark/adapters/cladder/background.py` must be `background_py_sha256`.

Every command below runs from `B\code_cladder_bg\` as `py -3.12 -I ...`. Your earlier R2 files (the CLadder release
file your registered build read, `cladder_sample.json`, the registered build `cladder_probe\`, and
`cloud_subset_sample.json`) are read where `B\work\CAUSAL_PHASE1.json` and your R2 records name them; check each
against the SHA-256 recorded there first, a difference is a STOP. Below, `<release>` is that CLadder release file,
`<sample>` is `cladder_sample.json` and `<registered build>` is `cladder_probe\`, each as a full quoted path.

## 1. (a) The background metadata file and its SHA-256

The background sentence is in the CLadder release's model metadata, keyed by `model_id`. Look for it, in this order,
names and sizes only until it is found:

1. the members of `data/cladder-v1.zip` (the zip you downloaded in R2, commit
   `3d2d1169b4b939a09048a6a75956c8972a93cc38`, SHA-256 in `CAUSAL_PHASE1.json`): list member names and sizes;
2. if no member is a v1 model metadata file, the files under `data/` of github.com/causalNLP/cladder at the SAME
   commit `3d2d1169b4b939a09048a6a75956c8972a93cc38` (names and sizes; download only the one file, by that commit,
   never a branch name, never Hugging Face, never v1.5).

A candidate is a file whose name marks it as v1 model metadata (for example a name holding `meta` and `model`). Then:

- record its name, byte size and SHA-256 (and the zip's member CRC, if it came from the zip);
- open it and record its FIELD NAMES only (the top-level form, list or mapping, and the names of one entry's
  fields); never a value in any hand-back;
- the tool reads `model_id` as the key and `background` as the sentence. If the file has no `background` field, or
  is keyed by another name, STOP and hand back the field names only: the lead changes nothing by guess;
- count: entries, distinct `model_id` values, entries with an empty or missing `background`; and how many of the
  432 drawn records in `<sample>` have a `model_id` with a non-empty background (expected 432).

Several candidates, or a v1.5 file only: STOP and hand back the names and sizes.

## 2. (b) Leakage review of every distinct background sentence

    py -3.12 -I "benchmark\adapters\cladder\background.py" review --input "<release>" --metadata "<metadata file>" --sample "<sample>" --table "..\work\cladder_bg_review_table.json" --template "..\work\cladder_bg_verdicts.json"

The table (private to you) has one row per distinct sentence of the 432 drawn records: the sentence, its item count,
its answers (yes, no) overall and by query type, whether it holds a digit or a percent sign, how many answer words
(yes, no) and direction words (increase, decrease, more, less, likely and their forms) it holds, and how many of its
items have their own `model_id` or `graph_id` as a word of it. The word counts are aids for your reading, never a
verdict.

The rule (D-1339): a sentence that gives only the causal graph's edges (which variable has a direct effect on
which), with the variables' names and the setting, is ALLOWED; that is the decision. Anything beyond the edge list
that bears on an answer is FLAGGED. Read every row yourself, sentence by sentence, against its items' answers,
query types and graphs (`graph_id` and the item's own given information), and fill each verdict in
`cladder_bg_verdicts.json` (true or false for each of the seven, and a short `note` in your own words). True means
flagged:

- `states_answer`: the sentence says, or makes plain, the yes or no answer of any of its items;
- `states_value`: it states a probability, a number, or the value of a quantity any of its items asks about;
- `states_direction`: it states the direction or sign of an effect (increases, decreases, more, less, helps,
  harms), beyond saying that one variable has a direct effect on another;
- `states_effect_nonzero`: it states whether the effect a question asks about exists or is nonzero, beyond the
  edge list (an edge alone says only that a direct effect is in the graph, and is allowed);
- `graph_mismatch`: it does not match the item's own graph: an edge is wrong, added or missing (check it against
  the item's `graph_id` structure and its given information);
- `values_or_wording`: it gives what the variables' values mean, or uses commonsense or anti-commonsense wording
  that implies an answer;
- `beyond_graph`: anything else that bears on an answer beyond the edge list.

A sentence whose items all share one answer is not a flag by that alone (many sentences cover few items); look
harder at it and say so in its note. Then:

    py -3.12 -I "benchmark\adapters\cladder\background.py" review-count --table "..\work\cladder_bg_review_table.json" --verdicts "..\work\cladder_bg_verdicts.json" --out "..\work\cladder_bg_review_counts.json"

Exit 0: no sentence flagged and no own id word. Exit 3: the counts are written and the line stops (`stop` names
the reason: flagged sentences, own id words). Exit 2: a verdict is not filled; fill it and run again.

Report from `cladder_bg_review_counts.json` only: sentences, items, flagged sentences, flagged items, flags per
question, sentences with digits, with a percent sign, with answer words, with direction words, with one answer only,
items with an own id word, and `stop`. Also the sentence, item and flagged counts restricted to the 144 CLadder ids
of `cloud_subset_sample.json` (count them with a short script in your own folder, `B\work\cladder_bg_count_144.py`,
record its SHA-256). Flagged model ids and sentences stay in your folder, never in a hand-back.

**If any sentence is flagged, or any item's sentence holds its own model or graph id (exit 3): STOP here.** Write
`_handoff\BCLADDER_BG_DONE.json` with status `stopped`, step `2`, and the counts above. Build nothing. The lead takes
the choice to Seckin.

## 3. (c) The derived input and the "CLadder with background" bundles

    py -3.12 -I "benchmark\adapters\cladder\background.py" derive --input "<release>" --metadata "<metadata file>" --background on --sample "<sample>" --out "..\work\cladder_with_background.json" --manifest "..\work\cladder_with_background_manifest.json" --refusal "..\work\cladder_with_background_refusal.json"

Exit 2 is a refusal (for example a drawn record whose `model_id` has no usable background): STOP and hand back the
refusal file's counts only (`records_missing`, the number of model ids with an empty entry and with conflicting
entries; the ids stay with you). A refusal record is never overwritten: a second one takes the name
`cladder_with_background_refusal.1.json`, and so on. On exit 0 record the manifest's `records` (expected 432),
`distinct_backgrounds`, `metadata_entries`, `unused_empty_entries`, `unused_conflict_entries`, `out_sha256`,
`input_sha256`, `metadata_sha256` and `sample_sha256` (the last three must equal what steps 0 and 1 recorded).
Metadata entries no drawn record uses are skipped and only counted.

Build twice into two new folders, with the registered command's settings and the derived input:

    py -3.12 -I "benchmark\adapters\cladder\adapter.py" build --input "..\work\cladder_with_background.json" --side holdout --sample "<sample>" --max-context 32768 --output-allowance 2048 --token-counter "benchmark\dryrun\token_counter.py" --out "..\work\cladder_bg_probe"
    py -3.12 -I "benchmark\adapters\cladder\adapter.py" build --input "..\work\cladder_with_background.json" --side holdout --sample "<sample>" --max-context 32768 --output-allowance 2048 --token-counter "benchmark\dryrun\token_counter.py" --out "..\work\cladder_bg_probe_2"

The token counter loads the pinned tokenizer offline; a `CounterRefused` is a STOP with its one-line reason, never a
fetch. Then, with a short script in your own folder, `B\work\cladder_bg_build_digest.py` (standard library only;
record its SHA-256):

- the build digest: every file under `cladder_bg_probe\` as `<relative path, forward slashes> <SHA-256>` lines,
  sorted, one SHA-256 over the joined lines; `cladder_bg_probe_2\` must give the same digest (else STOP);
- `items.json`'s item ids equal the registered build's `items.json` item ids, as sets and in count (432);
- for every document: its context text in the new build, with the first occurrence of `<its sentence>` plus one
  line feed removed, equals the registered build's context text of the same document byte for byte (count the
  documents where it does not; expected 0);
- the number of bundle files holding any of the key names `model_id`, `graph_id`, `story_id`, `desc_id`,
  `groundtruth` or `reasoning` (expected 0);
- documents cut by the context limit (expected 0);
- the registered build `cladder_probe\` still has the digest you computed the same way before step 3 (it is never
  written to).

Any count other than its expected value is a STOP with the counts. Keep `cladder_bg_probe_2\` until the lead's
hand-back of phase 2, then it may go (your own folder; use `tools/loop/safe_delete.py` if it holds a link).

## 4. (d) The leakage fingerprint inputs: seal

As R2 step 4a, with a short script `B\work\seal_cladder_bg.py` (standard library only; record its SHA-256):

- `roleb_sealed.tar.gz`: a gzip tar with exactly one FLAT member, `cladder_with_background.json` (the derived input
  of step 3, byte for byte; its 432 records are the changed documents);
- `roleb_seal.json`, exactly the keys the pinned check reads:
  `{"schema": "causal-b-seal-v1", "archive_sha256": <SHA-256 of roleb_sealed.tar.gz>,
    "members": {"cladder_with_background.json": <SHA-256>}, "b_mixes": <the same b_mixes as your R2 seal, or []>,
    "checks": [{"set": "cladder", "input": "cladder_with_background.json"}]}`
  (if your R2 seal had b_mixes, add their member files to the archive and `members` unchanged, so the check runs
  against your own digest too);
- reopen the archive: same member set, every member's SHA-256 equal to the seal; no member name looks like a key or
  credential;
- put both files in `_xfer\B_to_seals\cladder_background\` (create it; it does not exist yet).

The pinned check (`tools/loop/causal_b_check.py`) runs `benchmark/adapters/cladder/adapter.py leakage` on that
member: the frozen adapter builds the same documents your step 3 built, so the texts fingerprinted on the rented
machine are the bundle texts, background first. You never run the check.

Write `B\work\CLADDER_BG_PHASE1.json` (the worktree and commit, the metadata file's name and SHA-256, every script's
SHA-256, the derived input's and the archive's SHA-256, the build digest) and `_handoff\BCLADDER_BG_SEALED.json`:

    {"status": "sealed", "time": "<from the clock>", "metadata": {"sha256": ..., "bytes": ..., "entries": ..., "distinct_model_ids": ...},
     "review": {<the counts of step 2, both the 432 and the 144>},
     "derived": {"records": 432, "distinct_backgrounds": ..., "sha256": ...},
     "build": {"digest": ..., "documents": 432, "items": 432, "same_twice": true, "ids_equal_registered": true,
               "text_differs_beyond_sentence": 0, "id_key_files": 0, "cut": 0},
     "seal": {"archive_sha256": ..., "bytes": ..., "members": ..., "seal_json_sha256": ...}}

Counts and digests only. Then STOP this session.

## 4b. The lead's rented launch (not B)

A reuse-mode launch of the lead's leakage job (job name `causal-bgcheck-20261203`, the store
`causal-leak2-20261202` reused) runs your pinned check on the seal: `leakage` against the training digest with
`--embed --embed-device gpu`, against your own digest when `b_mixes` is not empty, and against the FinDVer reports
digest without `--embed`. The launch refuses unless both digest files have exactly the SHA-256 values in
`B_INPUTS.json`. The results come back as `roleb_results.tar.gz`; the lead copies it unopened to
`_xfer\lead_to_B\cladder_background_leakage\` and writes `RESULTS_SHA256.txt` there (line 1 the archive's SHA-256,
line 2 the time).

# Phase 2

## 5. Read the sealed results

Check `B\code_cladder_bg\` (HEAD `code_commit`, clean) and every file in `B\work\CLADDER_BG_PHASE1.json` against its
SHA-256; a difference is a STOP. Check the archive against line 1 of `RESULTS_SHA256.txt`, reopen it, check every
file against its `MANIFEST.json`, that every exit code is 0 (else STOP and report the codes), and that each output
names the digest SHA-256 values of `B_INPUTS.json` where it records them.

Count, per output (lead training digest, your own digest if any, FinDVer reports): documents checked (expected 432),
documents flagged, flagged per test (exact, shingle, embedding). Also the flagged count among the 144 ids of
`cloud_subset_sample.json`. Flagged source ids stay in your folder. The set is fixed (the registered 432 and its
144), so nothing is redrawn and nothing is excluded here: **if any document is flagged, STOP** after writing the
counts; the lead takes the choice to Seckin.

Write `_handoff\BCLADDER_BG_DONE.json`:

    {"status": "done" | "stopped", "time": ..., "step": ..., "results_sha256": ...,
     "leakage": {"lead": {"checked": ..., "flagged": ..., "by_test": {...}}, "own": {...} | null,
                 "reports": {"checked": ..., "flagged": ...}, "flagged_in_144": ...},
     "build_digest": <from phase 1, repeated>}

Counts and digests only. Then STOP.

## What this request does not do

No prompts file, no staging and no cloud subset for the rerun: those follow in a separate request once the lead has
the fix2 prompt pins (D-1336) and this hand-back. Corr2Cause is untouched. The registered build `cladder_probe\` and
every registered file stay as they are.
