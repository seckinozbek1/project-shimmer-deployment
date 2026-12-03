# Causal-readiness probe: the leakage proof before the read (D-S100 item 2, D-S102 item 3)

Written 9 November 2026, before any item of either set was drawn or read. The proof runs on the
WHOLE release of each set (CLadder's 10,112 records, Corr2Cause's test split) BEFORE THE DRAW, so
the draw takes its strata's full sizes from what is left and no stratum falls short through an
exclusion; its counts are recorded before any reply is read. A vekil agent audits this file, the digest's inputs and the counts
before the read (D-S100 item 2). The tool is `benchmark/adapters/common/leakage.py`, called as
`<set> adapter.py leakage-digest` and `leakage`; its proofs are in `scripts/causal_probe_checks.py`
(gate check 342).

## 1. What is compared, and against what

Every candidate item of each set (its document's text, each of its parts and each of its rules)
against every row of:

| Side | Sets | Who digests |
|---|---|---|
| training, tuning, calibration | the judge's rows (attempt 2e, `TRAIN_JUDGE_DATA.md`, train and held-out; the development mix), the auditor's mixes (`external/train_auditor/permissive_mix.json`, `dev_mix.json`, `auditor_session.json`), the producer's (v4 rows, the fresh tune and held-out sets of `PRODUCER_TRAINING_PLAN.md`), and any calibration set a recorded decision names before the read | the lead, from the rows' own files, never from benchmark material |
| development | every development item the lead holds (`external/*/dev/`) | the lead |
| the fresh set and the gate set (D-S100) | the sealed fresh set and the gate set | role B, in its own folder, from its own copies |

Each digest holds fingerprints only (hashes and vectors, never text) and its files' SHA-256.

The lead's side is two digest files (lead, 9 November 2026). `training_runs_leakage.json.gz` holds
every set above but one, all three tests. The judge's rows enter it as the `user` text of every row
of `rows[]` and `held_out[]` in the sealed session files where they survive
(`external/s05/T2E/replay_prompts.json`, attempt 2e, permissive mix; `external/s05/T/T_TRAIN/replay_prompts.json`,
attempt 1, both recipes, dev mix and permissive mix), the questions embedded in those files left
out; the digest names those sources. `findver_reports_leakage.json.gz` holds FinDVer's development
reports (`external/findver/dev/financial_reports/`, 256 files, 72,117 rows, about 314 million
characters), exact and shingle tests only: embedding them would take hours on the laptop for text
that is financial filings, not causal questions. Role B checks every release against both files,
the second without `--embed`.

## 2. The three tests, thresholds fixed now

- **Exact:** a whole text, a part or a rule, lower-cased words joined by one space, has the
  SHA-256 of a row's.
- **Shingle:** a part or a rule shares one 8-word run with any row (`overlap.py`'s rule; one
  shared run is enough).
- **Embedding:** the cosine between the vector of the document's parts and a row's vector is at
  least **0.90**, both from the declared embedding model (`scripts/embedding_store.py`, local files
  only, no fallback), unit-normalised. Both sides embed with the same model or the check refuses.

A document flagged by any test is excluded before the draw (`draw --exclude <leakage file>`, and
the same file to `build --exclude`), and the excluded count is recorded per test and per set. If
more than 5 percent of a set's documents are flagged, that set stops and the counts go to the lead (OTHER_DOMAIN_RULES section 1's
rule).

## 3. Source documents and groups

The probe draws only from CLadder v1 and Corr2Cause's test split. The test by source is a
declared record, checked by the vekil agent against each set's own record: no training, tuning,
calibration, development, fresh or gate set of this loop names CLadder, Corr2Cause, causalNLP or
their Hugging Face or Edmond records among its sources. One shared source is a stop. Within a set,
CLadder items that share a story (`story_id`) or graph stay in the sample; they are one set's
items, not leakage, and the report says the items are not independent within a story.

## 4. Where it runs, and how long

`leakage-digest --embed` and `leakage --embed` load the embedding model to embed text; that is an
embedding, not a model call and not a pipeline run, so both run on the laptop (D-388, D-399): the
lead's digest in the lead's session, role B's check in role B's. The device is `--embed-device`:
`cpu` by default and as the fallback, each only after free memory reads 3 GB or more (stop and wait
otherwise); or `gpu`, the laptop's GPU, only when nvidia-smi shows no compute process (no gate,
seal or other GPU job), the reading recorded in the digest and the check, the model released when
the command ends (D-399). The cosines are one matrix product
per chunk of documents (`leakage.near_by_embedding`, numpy): measured on the laptop, 2,000 random
1,024-dimension vectors against 10,000 took 0.7 seconds, so both releases against the digest take
seconds. The embedding dominates: measured on the laptop's CPU (9 November 2026, free memory 3.61
GB before the load), bge-m3 loaded in 22.5 seconds and embedded 200 invented texts of 80 words in
180 seconds, 0.90 seconds a text; on the laptop's GPU the same 200 took 4.6 seconds (load 34.5
seconds), about 0.023 seconds a text. On texts of the real rows' length mix (D-400: 200 invented
texts whose lengths were drawn from the auditor mixes' 24,000 rows, mean 645 characters, median
553, most 2,510; the rows' lengths only, read 9 November), the laptop's GPU (0 MiB in use, 0
percent utilisation before the load) took 6.7 seconds, 0.033 seconds a text (load 26.8 seconds);
the model was released at once (0 MiB after).

**State, 10 November 2026, 02:30.** The whole run was stopped by the host for low memory, so the lead's digest is made in parts (`tools/leakage_digest_parts.py`; its merge equals `leakage.digest` plus `write_digest` byte for byte, decompressed, `tools/leakage_digest_parts_proof.py`). Digest A: 18 files, 63,861 rows, 7 embedding parts of 10,000; the shingle and exact parts are done, embedding parts 0 to 2 of 6 are done (365, 417 and 670 seconds on the laptop's GPU, batch 16), the part files, the judge's extracted row files (`judge/`) and the mix lists (`mixes_A.txt`, its judge paths pointing there, and `mixes_B.txt`) copied to `external/causal_digest_work/` in the main checkout (gitignored, outside `external/s05`), each file's SHA-256 in its `SHA256SUMS` (69 files; that list's own SHA-256 `3090b7e3f7ec35eb59179a62b1403f421f2c9d8ea4bb391413063f632539e7ca`). Resume from the main checkout: `tools/leakage_digest_parts.py embed external/causal_digest_work/mixes_A.txt external/causal_digest_work <k> 10000` for k 3 to 6, each with the GPU idle, then `merge`. Next: parts 3 to 6, the merge, then FinDVer's reports digest (255 files), its size measured first, since the check loads a whole digest into memory.

**Truncation.** The model embeds a row up to its length limit (`max_seq_length`, read from the
model and recorded; for the lead's digest it is set to 1,024 tokens to bound memory on the laptop's 8 GB card, recorded in the digest's `embedding_settings`, and the rows over it are counted; a probe item is far below 1,024 tokens, so its vector is the same under either limit); past it the embedding test sees nothing and only the exact and shingle tests
cover the rest of the row. The digest records the rows over the limit (`rows_over_length_limit`,
estimated as characters / 4). On the auditor mixes, 0 of the 24,000 rows run past 32,768
characters (about 8,192 tokens); the judge's and producer's rows are counted when the lead's digest
runs. A row is an element of a mix file's lists, never the whole file (`leakage.rows_of`: the
auditor's mix files are objects holding their rows under `rows` and `held_out`; lists inside nested
objects are read too), and the digest records each file's row count (`rows_per_file`), which the
vekil compares with each file's own count before the read.

**One device for both sides (D-400).** The GPU when nvidia-smi reads it idle, the CPU if not; the
same for the lead's digest and role B's check: the digest records its device and the check
refuses another (`leakage.embedding_sides_agree`). Idle means at most 1,024 MiB in use and 10
percent utilisation (`leakage.gpu_idle`): a desktop application nvidia-smi lists as a compute
process at 0 MiB (measured 9 November) is not a job, while a gate, a seal or a model load is. Both sides record the model name the digest carries. Without `--embed` the exact and
shingle tests run anywhere with the standard library.

## 5. What it cannot show

That the public text of CLadder or Corr2Cause was not in the base model's own pretraining. That is
stated beside every figure as a limitation (Annex B.10).

## 6. Forecast

No USD: both run on the laptop. On the GPU, at the measured 0.033 seconds a text on the real
length mix: the lead's digest, about 6 minutes per 10,000 rows (the auditor mixes alone are
24,000 rows, about 13 minutes), and role B's check of both releases, about 11,300 records, about
6 minutes, each with about half a minute of load. On the CPU, at 0.90 seconds a short text and
more for longer ones, hours; the CPU is the fallback only. Rows longer than the measured mix take
longer, so these are lower bounds for files whose rows are longer. No Claude usage beyond the vekil audit.
