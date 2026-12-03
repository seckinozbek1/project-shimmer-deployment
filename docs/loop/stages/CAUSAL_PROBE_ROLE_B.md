# Causal-readiness probe: the request to role B (D-S78, D-362)

For the lead to hand to a role B session. H17: only role B downloads, opens or searches the
data, and role V only to check B's sample. The items and the key never pass the lead's side
(ruling 1, D-360): B stages and seals the bundles into `_xfer\B_to_R\`, the keys go to
`_xfer\B_to_C\`, the run's outputs go to `_xfer\R_to_C\`, and role C judges and scores
(`CAUSAL_PROBE_ROLE_C.md`); the lead reads only counts, digests and C's builder-safe summary. This
request carries out `CAUSAL_PROBE_PLAN.md` (the plan) with the CLadder and Corr2Cause adapters of
`benchmark/adapters/` (D-362); for these two sets it supersedes
`docs/loop/stages/targets/OTHER_DOMAIN_ROLE_B_REQUEST.md`. Where this file and the plan differ,
the plan wins and B stops and reports the difference. Every command runs with `py -3.12 -I` from
`B\code\`.

## 0. Refuse to start without the freeze

1. The lead names the frozen tag in `B_INPUTS.json`, with the ledger, the forecast and the
   storage forecast the sealer needs, and the lead's leakage digest of section 4. B clones the tag into
   `B\code\` and computes, for every file in the plan's section 9 freeze table, the SHA-256 at the
   tag with CRLF folded to LF. A digest that differs, or a file missing, stops B before any
   download.
2. B records the tag, its commit and every digest in its seal manifest (section 9).

## 1. Downloads, into B's own folder

| Set | Source, pinned | File | Never |
|---|---|---|---|
| CLadder v1 | github.com/causalNLP/cladder at commit `3d2d1169b4b939a09048a6a75956c8972a93cc38` (2024-05-29) | `data/cladder-v1.zip` (7,168,720 bytes, git blob `6e575fdb82e617103a60bc8ecc1a8a9ce4957d57`); inside it, `cladder-v1-balanced.json` | anything from Hugging Face; any v1.5 file |
| Corr2Cause | Edmond, doi:10.17617/3.VYGWHY, version 3 (2024-01-10) | `corr2cause_supplementary.zip`, file id 246556, 100,832,508 bytes, MD5 `ea5cabe261a73ba951a06d4dc692d59d`; inside it, the test split of the default (unperturbed) set | Hugging Face; any train, dev or perturbation file |

Each download is checked against its size and checksum (stop on a mismatch); B records the SHA-256
of every file it reads.

## 2. Checks before anything is drawn (stop on any failure; send the line)

1. Licences: the CLadder repository's `LICENSE` at the pinned commit reads "MIT License" and
   "Copyright (c) 2023 CausalNLP"; the Edmond record's metadata states "CC0 1.0"; no README, file
   or page B reads states a non-commercial, no-derivatives, research-only, access-restricted or
   other limiting term (H13). On any, stop that set and send the exact words, no counts.
2. Corr2Cause's test split: exactly one file in the zip whose name marks it as the default set's
   test split; none or several, stop and send the file names only.
3. Field names, names only: send EVERY field name of a CLadder record, `meta`'s sub-keys included,
   and every column of Corr2Cause's test file (never a value). They must hold CLadder's
   `question_id`, `given_info`, `question`, `answer` and `meta` with `rung` and `query_type`, and
   Corr2Cause's `input`, `label` and `template`; a name both in `meta` and outside it is refused by
   the adapter. If any is missing, stop: the lane corrects the adapter, not B.
3a. Counts only, before the draw (D-388, D-398): for every field of a record, `meta`'s sub-keys
   included, the number of records in which it holds text of five words or more. The fields the
   adapter declares never in a bundle (`NEVER_IN_A_BUNDLE`: CLadder's `reasoning`, the worked
   answer, among them) are reported apart and never stop the set. Any other field the adapter does
   not join (CLadder joins `given_info` and `question`; Corr2Cause splits `input`) that holds such
   text in more than half the records may carry the graph's sentences elsewhere: stop that set and
   send the field's name and count, never a value. The lane then corrects the adapter.
3b. Every file of each release, by name and size in bytes (every member of each zip), so a graph or
   story kept in a separate file is seen (D-398). Names and sizes only. A file other than the one
   the draw reads (CLadder's `cladder-v1-balanced.json`, Corr2Cause's test file) is listed, not read;
   B waits for the lead's word on the names before the draw, and never adds a file to an item.
4. `benchmark/adapters/<set>/adapter.py bands --input <file>` runs for each set (a refusal is a stop).

## 3. Population counts

The adapters' `draw` writes them into each sample file (section 5): CLadder per `<rung>:<query
type>` (unlisted types counted apart), Corr2Cause per `template` value. B also sends the record
counts (CLadder: the README gives 10,112, the arXiv v1 paper 10,560 for "v1.0"; Corr2Cause: 1,162
in the paper).

## 4. The leakage proof (D-S100 item 2, D-S102 item 3; `CAUSAL_PROBE_LEAKAGE.md`)

1. B makes its own digest of the sets it holds (the fresh set and the gate set), fingerprints only:

       benchmark/adapters/cladder/adapter.py leakage-digest --mix fresh=<fresh rows> --mix gate=<gate rows> --embed --embed-device gpu --out b_sets_digest.json.gz

2. For each set, against the lead's digest (`training_runs_leakage.json.gz`, in B's inputs) and
   B's own:

       benchmark/adapters/<set>/adapter.py leakage --digest training_runs_leakage.json.gz --input <file> --embed --embed-device gpu --out <set>_leakage_lead.json
       benchmark/adapters/<set>/adapter.py leakage --digest b_sets_digest.json.gz --input <file> --embed --embed-device gpu --out <set>_leakage_b.json

   and against the lead's second digest, FinDVer's development reports, exact and shingle tests
   only (no `--embed`; the digest holds no vectors and the check refuses `--embed` against it):

       benchmark/adapters/<set>/adapter.py leakage --digest findver_reports_leakage.json.gz --input <file> --out <set>_leakage_reports.json

3. The check runs on the WHOLE release, before the draw. The flagged documents of both outputs are
   excluded from the draw (`draw --exclude`, a file merging all three lists) and from the build;
   more than 5 percent of a set's documents stops that set (send the counts). It loads the
   embedding model to embed text (an embedding, not a model call) on the device the lead's digest
   records (D-400; the check refuses another): the lead's digest was made on the laptop's GPU, so
   every `--embed` command above takes `--embed-device gpu` and runs only when nvidia-smi reads the
   GPU idle (at most 1,024 MiB in use and 10 percent utilisation, `leakage.gpu_idle`, the reading
   recorded), with free memory at 3 GB or more; stop and wait otherwise (`CAUSAL_PROBE_LEAKAGE.md`
   section 4).
   All three outputs (counts and source ids only) go to `_xfer\B_to_lead_dev\counts\` for the vekil
   audit, and the embedding model they name must be the same.

## 5. The draws (the plan's section 2; the adapters' own `draw`)

    benchmark/adapters/cladder/adapter.py draw --input cladder-v1-balanced.json --exclude cladder_excluded.json --out cladder_sample.json
    benchmark/adapters/corr2cause/adapter.py draw --input <test file> --exclude corr2cause_excluded.json --out corr2cause_sample.json

Expected: CLadder 432 (144 per rung: 48 per query type in rungs 1 and 2, 36 in rung 3); Corr2Cause
300 (50 per class). Seed `20261108`; per stratum (`<rung>:<query type>`, or the `template` value)
the stratum's ids sorted as strings, `random.Random("20261108:" + stratum).sample(ids, k)`, then
sorted (`common/compare.py draw_ids`). The CLadder id is `question_id`; the Corr2Cause id is the
record's zero-based position among the data records, a header line not counted. A short stratum
gives its share by the plan's section 2.1 rule (`compare.allocate`).

## 6. Builds

    benchmark/adapters/cladder/adapter.py build --input cladder-v1-balanced.json --side holdout --sample cladder_sample.json --max-context N --output-allowance N --token-counter <file.py> --out cladder_probe
    benchmark/adapters/corr2cause/adapter.py build --input <test file> --side holdout --sample corr2cause_sample.json --max-context N --output-allowance N --token-counter <file.py> --out corr2cause_probe

N and the token counter are the lead's, for the reading agent's model. Build twice and compare byte
for byte. The adapters give each item an opaque id and keep `reasoning`, the graph and story ids,
the model id and every other field they declare out of every bundle.

## 7. The prompts files

    benchmark/baselines/causal_probe.py build --bundles cladder_probe --out causal_probe_prompts_cladder.json
    benchmark/baselines/causal_probe.py build --bundles corr2cause_probe --out causal_probe_prompts_corr2cause.json

Each holds, per item, B1's prompt (as bare_model renders it from the bundle) and the fields prompt,
and never reads an `answer_key.json`. B records each file's SHA-256.

## 8. Staging and sealing, one sealed bundle per set

1. The workload: the build's first bundle by document id, staged by `tools/stage_workload.py`
   (it never copies a key), with the set's prompts file added at the workload's root as
   `replay_prompts.json`; archived reproducibly (sorted entries, fixed timestamps, LF endings) as
   B's test archive, and B's seal manifest written for it (`archive_sha256` and the fields of
   section 9).
2. The passes file: `[{"name": "causal_probe", "replay": true, "args": ["--paths", "sdpa"]}]`.
3. The seal, outside the repository, from `B\code\`:

       tools/prepare_ordinary_final_run.py --arm B1 --exposure sealed --test-manifest <B's seal manifest>
           --workload <test archive> --items <set>_probe/items.json --b1-checkpoints passes.json
           --ledger <ledger> --forecast-minutes <F> --storage-forecast-usd <S> --output-dir <B folder>\sealed_<set>

   The sealer takes `replay_prompts.json` out of the workload into the bundle's support file and
   declares it as role B's own (`source: test_archive`); the runner admits it in a sealed run only
   (D-362).
4. Copy each sealed bundle and its manifest to `_xfer\B_to_R\`.

## 9. What goes where

| Folder | Files |
|---|---|
| `_xfer\B_to_R\` | the two sealed bundles and a copy of each manifest; the two prompts files (`causal_probe_prompts_cladder.json`, `causal_probe_prompts_corr2cause.json`, byte for byte the `replay_prompts.json` sealed in each test archive), for role R's cloud reference arm (`CAUSAL_PROBE_ROLE_R.md`); each prompts file's SHA-256 is in the manifest |
| `_xfer\B_to_C\` | each build folder with its `answer_key.json` files, `items.json` and `parts.json` (the adapters' scorer reads them); the two prompts files; the two sample files; the manifests |
| `_xfer\B_to_seals\` | the hash-only manifests |
| `_xfer\B_to_V\` | per set the pinned source, the sample file, the build's `items.json` and `parts.json` digests and the prompts file's digest, for V's check (section 10) |
| `_handoff\` | `BCAUSAL_DONE.json` (status word and time only), the heartbeat, and `B_SIZES_CAUSAL.json` (items per set and per stratum, the record counts, the leakage counts per test; counts only) |

The seal manifest holds: the frozen tag, its commit and every digest of section 0; the sources, the
pinned commit and record version, every downloaded file's size, checksum and SHA-256; the terms read
in section 2, word for word; the field names; the sample files' SHA-256; each build's `items.json`
and `parts.json` SHA-256; each prompts file's SHA-256; each archive's and bundle's SHA-256. Nothing
B writes reaches the repository, and nothing but the counts and source ids of section 4 reaches
`_xfer\B_to_lead_dev\counts\`.

## 10. Role V

Before sealing, V downloads the two pinned sources itself and, from the frozen tag, runs the same
`draw` and `build` commands; V checks that each sample file and each build's `items.json` and
`parts.json` are byte for byte B's, that each prompts file built from V's build is B's, and that the
keys are the sources' answers. V writes its findings to `_xfer\V_to_B\`; B fixes before sealing.

## 11. What role B never does

No generation call (the embedding model loads only for the leakage check of section 4), no read
of a reply, no change to the plan's sizes, seed or rules, no other split, no
item from a source whose terms failed section 2, nothing written in the repository, and nothing sent
to the lead but counts, digests and status.

## 12. Forecast for role B

Downloads of about 108 MB; checks, draws, builds, prompts files and two seals are short scripts and
two sealer runs. About 45 minutes of one role session, no rented machine, no cost.
