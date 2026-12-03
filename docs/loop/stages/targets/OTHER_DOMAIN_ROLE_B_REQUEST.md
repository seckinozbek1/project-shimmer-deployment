# Request to role B: PUBHEALTH (D-S77, D-S85), CLadder and Corr2Cause (D-S78)

For the lead to hand to role B under IV.10a, as one session's inputs. Written 9 November 2026 by the
lane `other-domains`, before any test item was read by anyone in this loop. The rules this request
carries out are `docs/loop/stages/targets/OTHER_DOMAIN_RULES.md` and, for the probe,
`docs/loop/stages/CAUSAL_PROBE_PLAN.md` (`lane/causal`); where the two differ the plan wins on the
probe, except for the five points of OTHER_DOMAIN_RULES.md section 3.4, which `lane/causal` confirms
first (step 0). Nothing here is the fresh set, and nothing in it touches `external/s05/D-S56/`.

**D-362: for CLadder and Corr2Cause, `docs/loop/stages/CAUSAL_PROBE_ROLE_B.md` governs every step
(the licensed sources, the checks, the overlap check, the draw, the build, the prompts file and the
sealed bundles). The CLadder and Corr2Cause rows and lines below are superseded by it and are kept
only so the record shows what changed; this request now carries out PUBHEALTH alone.**

## 0. Before the session (the lead)

1. `lane/causal` confirms OTHER_DOMAIN_RULES.md section 3.4 (the stratum strings of the seed, the
   CLadder document and rule) or commits its own reading; the commit role B runs at is the one that
   holds both.
2. The lead makes the overlap digest from the training mixes' own row files, never from benchmark
   material, at that commit, and puts it in B's inputs folder:

   ```
   py -3.12 -I benchmark/adapters/pubhealth/adapter.py overlap-digest ^
     --mix judge_2e=<2e train rows> --mix judge_2e_heldout=<2e held-out rows> ^
     --mix judge_dev_mix=<dev_mix rows> ^
     --mix auditor_permissive=external/train_auditor/permissive_mix.json ^
     --mix auditor_dev=external/train_auditor/dev_mix.json ^
     --mix auditor_session=external/train_auditor/auditor_session.json ^
     --mix producer_v4=<producer v4 rows> --mix producer_fresh=<fresh_tune.json and fresh_heldout.json, one --mix each> ^
     --out training_runs_digest.json.gz
   ```

   The judge's rows are those of `docs/loop/stages/TRAIN_JUDGE_DATA.md` (attempt 2e, manifest
   `68ed0c91...`; the record names `external/train/built_a2e`), the producer's those of
   `docs/loop/PRODUCER_TRAINING_PLAN.md` (676 rows, and the fresh sets `2d5d1558...`,
   `721af11d...`). The digest holds hashes and file digests only. Its SHA-256 goes in the session's
   inputs record.

## 1. Downloads (B's folder only; these exact files and revisions)

| Set | File | From | Revision |
|---|---|---|---|
| PUBHEALTH | the card's `pubhealth_source` TEST split, as the parquet conversion `refs/convert/parquet`, `pubhealth_source/test/0000.parquet`, converted to a JSON list of records with every field kept and `label` left as its integer | huggingface.co/datasets/bigbio/pubhealth | record the commit and the parquet file's SHA-256 |
| CLadder | `data/full_v1.5_default.csv` | huggingface.co/datasets/causal-nlp/CLadder | `18d684e444ed07cc57ae0f3a91ee983a79b8119a` |
| Corr2Cause | `test.csv` | huggingface.co/datasets/causal-nlp/corr2cause | `42ba12c769e11ff6427c9f52d7db58e3f9bf3e53` |

Never a train or validation split of PUBHEALTH (the train split is no input of any step), never
Corr2Cause's `train.csv` or `dev.csv` or a perturbation file, never another CLadder file. Record the
SHA-256 of every file as received.

## 2. Checks before anything is drawn (stop on any failure; send the line)

1. Licences: the three repositories' `LICENSE` files read MIT (neemakot/Health-Fact-Checking,
   causalNLP/cladder, causalNLP/corr2cause), and no README, card or data folder names an NC, ND or
   other restriction (H13). Stop on any.
2. Headers, names only: CLadder's CSV header row must hold `id`, `prompt`, `label`, `rung` and
   `query_type`; send the whole header row (column names only). If any is missing, stop and send the
   names: the adapter's PROVISIONAL constants are corrected by the lane, not by you.
3. PUBHEALTH's test split carries a label in every record (an integer 0 to 3). Count and send the
   records per label value.
4. Corr2Cause's version (D-376): send the dataset commit, the SHA-256 of `test.csv`, its data row
   count (1,162 expected, the paper's v3 test split) and whether the repository's README or the
   card names the data version; stop if the count differs.
5. `py -3.12 -I benchmark/adapters/<set>/adapter.py bands --input <file>` runs for each set
   (Corr2Cause and CLadder refuse a row they cannot read, by design: a refusal is a stop).

## 3. The overlap check (D-S77 item 1)

For each set:

```
py -3.12 -I benchmark/adapters/<set>/adapter.py overlap --digest training_runs_digest.json.gz --input <file> --out <set>_overlap.json
```

The output holds counts and source document ids (article SHA-256s or row numbers), never text.
Rule (OTHER_DOMAIN_RULES.md section 1): the documents it lists are excluded before the draw; if
they are more than 5 percent of the set's documents, stop that set and send the counts.

## 4. The draws (seeded, by the adapters' own `draw`)

```
py -3.12 -I benchmark/adapters/pubhealth/adapter.py draw --input <file> --side development --exclude pubhealth_overlap.json --out pubhealth_dev_sample.json
py -3.12 -I benchmark/adapters/pubhealth/adapter.py draw --input <file> --side holdout --exclude pubhealth_overlap.json --out pubhealth_sealed_sample.json
py -3.12 -I benchmark/adapters/cladder/adapter.py draw --input <file> --exclude cladder_overlap.json --out cladder_sample.json
py -3.12 -I benchmark/adapters/corr2cause/adapter.py draw --input <file> --exclude corr2cause_overlap.json --out corr2cause_sample.json
```

Expected sizes: PUBHEALTH about 52 development and about 255 holdout claims (15 and 75 per label,
unproven short); CLadder 360 (120 per rung); Corr2Cause 300 (50 per class). Each sample file holds
ids, quotas, drawn counts and the population counts, never text or gold.

## 5. Builds

At the commit of step 0, with the main reading agent's token counter and the context and output
allowance the lead names for B1:

```
py -3.12 -I benchmark/adapters/pubhealth/adapter.py build --input <file> --side development --sample pubhealth_dev_sample.json --exclude pubhealth_overlap.json --max-context N --output-allowance N --token-counter <file.py> --out pubhealth_dev
py -3.12 -I benchmark/adapters/pubhealth/adapter.py build --input <file> --side holdout --sample pubhealth_sealed_sample.json --exclude pubhealth_overlap.json --max-context N --output-allowance N --token-counter <file.py> --out pubhealth_sealed
py -3.12 -I benchmark/adapters/pubhealth_four/adapter.py build --input <file> --side development --sample pubhealth_dev_sample.json --exclude pubhealth_overlap.json --max-context N --output-allowance N --token-counter <file.py> --out pubhealth_four_dev
py -3.12 -I benchmark/adapters/cladder/adapter.py build --input <file> --side holdout --sample cladder_sample.json --max-context N --output-allowance N --token-counter <file.py> --out cladder_probe
py -3.12 -I benchmark/adapters/corr2cause/adapter.py build --input <file> --side holdout --sample corr2cause_sample.json --max-context N --output-allowance N --token-counter <file.py> --out corr2cause_probe
```

Build twice and compare byte for byte; send the SHA-256 of each build's `items.json` and
`parts.json` and the count of documents, items and cut documents.

## 6. What goes where

| What | Where | Why |
|---|---|---|
| `pubhealth_dev` (bundles, `items.json`, `parts.json`; each bundle's `answer_key.json` included) | `_xfer\B_to_lead_dev\pubhealth_dev\` | the development part, read once by the whole system beside B1 (D-S77 item 2); exposed |
| `pubhealth_four_dev` (the same claims under the four-label entry, for B1 and the cloud reference, D-376) | `_xfer\B_to_lead_dev\pubhealth_four_dev\` | the four-label figure where an arm can write it |
| `pubhealth_sealed` | stays in B's folder, untouched | enters only by an open amendment of the preregistration, before any sealed material is opened (D-S77 item 2, D-S34 item 4) |
| `cladder_probe`, `corr2cause_probe` without any `answer_key.json`, staged by `tools/stage_workload.py` (it never copies a key) | `_xfer\B_to_R\` | the probe's run: both arms on the same items, scored once (D-S78 item 1) |
| each probe build's `answer_key.json` files and `items.json` | `_xfer\B_to_C\` | the scorer alone reads gold |
| the four sample files, the three overlap files, the bands outputs | `_xfer\B_to_lead_dev\counts\` | counts, ids and digests only |
| `_handoff\B_OTHER_DOMAINS_DONE.json` | `_handoff\` | the time it finished, every file's SHA-256 above, the per-label and per-stratum counts, every stop line |

Send nothing else. No item text, claim, question, premise, hypothesis or label goes to the lead.

## 7. Never

No test item is read beyond what a command above prints (counts). No prompt, rule, threshold,
mapping, field schema or recipe is changed on anything seen here; a fault is reported, and the
lane fixes it for a later draw only. No training, tuning or calibration on any of these items, ever
(D-S78 item 1, D-S71 item 1). No train split is downloaded in this session. No key value anywhere.
