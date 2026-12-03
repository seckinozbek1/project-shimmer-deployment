# Causal leakage fingerprints on a rented machine: what exists, what must be built (2 December 2026)

Written 2026-12-02 by a lead helper under D-1162 item 4 and Seckin's 12:37 rule (G-20261202-1238b: every
fingerprint or leakage file build and every embedding goes to a rented machine or the cloud API, nothing heavy
on the laptop). Read only; nothing launched or spent.

## 1. What the causal read needs

The beta pre-registration (CAUSAL_PROBE_BETA_PREREG_20261130.md) keeps the plan's leakage proof
(CAUSAL_PROBE_LEAKAGE.md). Role B checks every release against two lead-side digest files before any draw:

| File | Content | Tests | Size |
|---|---|---|---|
| `training_runs_leakage.json.gz` | the judge rows (`user` text of `rows[]` and `held_out[]`) of the sealed session files `external/s05/T2E/replay_prompts.json` and `external/s05/T/T_TRAIN/replay_prompts.json`, questions left out | exact, shingle, embedding (bge-m3, cosine 0.90, 1,024-token cap) | 18 mix files, 63,861 rows, 7 embedding parts of 10,000 |
| `findver_reports_leakage.json.gz` | FinDVer's development reports, `external/findver/dev/financial_reports/` | exact and shingle only | 256 files, 72,117 rows, about 314 million characters |

Both were made on the laptop on 9 and 10 November with `tools/leakage_digest_parts.py` (merged now with
lane/causal-beta), and are gone; their SHA256SUMS list (3090b7e3) is gone with `external/causal_digest_work/`.
The role B request (REQUEST_ROLE_B_CAUSAL_PROMPTS.md, 6daddd31) stops at its step 4 until both digests and
their SHA-256 are in `B_INPUTS.json`.

## 2. Why no start file can be written today

No existing rented route runs this job:

- `tools/loop/light_run.py` runs only the pipeline (B3) and the bare-model replay pass (B1) on staged items.
- EMBED-ROUTE-A (`benchmark/baselines/embed_records.py`, replay pass `embed-records-v1`) embeds records into
  the choice-build fingerprint's `vectors.data` layout, not into `leakage.write_digest`'s format; it has no
  exact or shingle stage, and its merge is that fingerprint's, not `leakage_digest_parts.py merge`.
- `tools/loop/suite_launch.py` runs exactly its pinned test commands (TEMPLATES pinned by SHA-256), nothing else.

A start .cmd naming any of these would either refuse or build a file the role B check cannot read.

## 3. The smallest honest build (one launch for both files)

Extend `tools/loop/suite_launch.py` with one more pinned command kind, `leakage-digest` (a new TEMPLATES entry
and its SHA-256, the same guard, ledger, reaper, key refusal, terminate-and-confirm, scp back), that on one A10:

1. receives the pinned commit as a verified git bundle and a pinned input folder with exactly: the two sealed
   session files above and FinDVer's 256 report files (byte copies, each held to its SHA-256 in the manifest),
   and the two mixes lists (`mixes_A.txt`, `mixes_B.txt`) rebuilt on the laptop from the record (small text,
   no embedding);
2. loads bge-m3 from the light path's sealed asset archive on the persistent file system (check that the pin
   carries it; if not, ASSET-BUILD-A adds it once, which is its own step);
3. runs `leakage_digest_parts.py index`, `exact` and `shingles` per file, `embed` for parts 0 to 6 of digest A
   (GPU, batch 16, the 1,024-token cap as recorded), then `merge` twice, digest B without `--embed`;
4. writes both `.json.gz` files, their SHA-256 and the run's `embedding_settings`, and brings them back.

Proof before any launch: `tools/leakage_digest_parts_proof.py` (the merge equals `leakage.digest` plus
`write_digest` byte for byte) on fixtures, plus suite_launch's own neutralise, fail, restore, pass checks for
the new kind.

Forecast: embedding 63,861 rows at the laptop GPU's measured 0.033 s a text is about 35 minutes (an A10 is
not slower); FinDVer's exact and shingle passes on 314 million characters are CPU work, not measured, taken as
up to 60 minutes; upload of about 0.5 GB and setup about 15 minutes. One A10, about 2 hours billed:
about 2.6 USD, guard about 3.4 USD (2 x 1.29 x 1.3), cap 5 USD. Inside the per-step pre-approval.

## 4. A rule question the build raises (for the lead)

Role B's own check embeds the probe items with the same model (D-400: one device for both sides,
`leakage.embedding_sides_agree`). Under the 12:37 rule that embedding also may not run on the laptop. Options:

- (a) role B's step 4 runs on a rented machine too, through the same new command kind with role B's inputs
  (role B holds the items; the lead must not), which needs a role B launch path that does not exist; or
- (b) the lead's launch carries role B's items only as sealed, hashed files role B prepared, and returns counts
  and ids only (GATE-LEAKAGE-A's split form), which changes H17's practice and needs a dated decision; or
- (c) Seckin allows role B's small check embedding (about 1,500 short texts, under a minute on the GPU) on
  the laptop as an exception to the 12:37 rule.

Until one is chosen, role B's causal prompts session cannot pass its step 4, so the cloud read (A) and the
local arms (B) both wait on it.
