# Causal-readiness probe: the scoring request to role C (D-S78, D-362)

For the lead to hand to a role C session after the probe's two sealed runs. Role C is the only
reader of the keys and of the replies; the lead sees only C's builder-safe summary. It follows
`CAUSAL_PROBE_PLAN.md` (the plan) and `CAUSAL_PROBE_ROLE_B.md`. Every command runs with
`py -3.12 -I` from `C\code\`, the frozen tag named in the manifests.

## 1. Inputs

- From `_xfer\B_to_C\`: per set the build folder (bundles with `answer_key.json`, `items.json`,
  `parts.json`), the prompts file, the sample file, the manifests.
- From `_xfer\B_to_seals\`: the hash-only manifests.
- From `_xfer\R_to_C\`: each run's collected evidence, holding the replay pass's folder
  (`evidence/b1/causal_probe/`: `replay_measurement.json` and `audit/model_replies/`) and the run
  seal.

## 2. Checks before scoring (any failure voids that set's score)

1. Every file of the plan's section 9 freeze table has, at the clone, the digest the table gives
   (CRLF folded to LF), and the same digests are in B's manifest; the scorer's row
   (`benchmark/adapters/common/compare.py`) goes to `_handoff\C_SCORER.json`.
2. C's copy of each manifest, the copy in `_xfer\B_to_seals\` and the run seal agree (11.8.2).
3. The replay measurement's `prompts_sha256` is the sealed prompts file's, and `complete` is true;
   an incomplete pass is scored as it stands and reported as incomplete, and `decide` refuses it
   (`compare.complete`: every planned item in both arms), so no verdict is written.
4. Before the read, the single read is entered in `docs/loop/HELDOUT_OPENINGS.md` (D-S100 item 2,
   D-S102 item 3): C writes the entry's text (the set, the frozen tag, the bundle digests, the time,
   "read once by role C") to `_handoff\C_HELDOUT_OPENING_CAUSAL.txt`, and the lead commits it
   before C scores.

## 3. Judging and scoring, once

Per set (`<set>` cladder or corr2cause):

    benchmark/baselines/causal_probe.py judge --prompts causal_probe_prompts_<set>.json --run <evidence>/b1/causal_probe --out judged_<set>
    benchmark/adapters/<set>/adapter.py label --items <set>_probe/items.json --arm B1 --runs judged_<set>/b1 --out b1_<set>.json
    benchmark/adapters/<set>/adapter.py label-fields --items <set>_probe/items.json --answers judged_<set>/answers_<set>.json --out fields_<set>.json
    benchmark/adapters/<set>/adapter.py score --labels b1_<set>.json --bundles <set>_probe --out score_b1_<set>.json
    benchmark/adapters/<set>/adapter.py score --labels fields_<set>.json --bundles <set>_probe --out score_fields_<set>.json
    benchmark/adapters/<set>/adapter.py report --labels b1_<set>.json --bundles <set>_probe --population <set>_sample.json --out report_b1_<set>.json
    benchmark/adapters/<set>/adapter.py report --labels fields_<set>.json --bundles <set>_probe --population <set>_sample.json --out report_fields_<set>.json
    benchmark/adapters/<set>/adapter.py compare --a fields_<set>.json --b b1_<set>.json --bundles <set>_probe --out compare_<set>.json

Then, once:

    benchmark/adapters/cladder/adapter.py decide --cladder compare_cladder.json --corr2cause compare_corr2cause.json --cladder-sample cladder_sample.json --corr2cause-sample corr2cause_sample.json --out decision.json

The cloud reference arm (plan section 4.3) is run by role R, never by C (D-398: C holds the keys
and generates no reply). Its pass folder (`benchmark/baselines/causal_probe_cloud.py`'s, with
`cloud_pass.json`) comes from `_xfer\R_to_C\`. A pass that did not answer every prompt is
reported as "incomplete: n of N" from its `cloud_pass.json` (`answered`, `of`), never scored as
complete. It is judged the same way into `judged_<set>_cloud` (its run must record the same
`prompts_sha256`), labelled with `--arm B1` and `label-fields` as above into
`b1_cloud_<set>.json` and `fields_cloud_<set>.json`, and scored and reported; it enters no
`compare` or `decide`, and its figures are reported beside the local arms', labelled.

`judge` computes the fields arm's answers with the pinned engine (it refuses another) and writes
B1's labels in bare_model's form; the adapters' scorer is the only reader of a key. Each runs once;
none is changed.

## 4. Outputs

- The full report, in C's folder and in `_seckin\`: every output above and a short reading of
  them beside the plan's section 6 figures with their labels and differences named, the factor
  record (plan section 4.2) stated beside any difference.
- The builder-safe summary, in `_handoff\C_builder_safe\causal_probe.json`: aggregates only. Per set
  and arm: items, accuracy (and for Corr2Cause F1, precision and recall), as drawn and reweighted,
  with intervals; per rung and per class the same; coverage; `decision.json` (each set's primary:
  CLadder's McNemar p, Corr2Cause's paired-bootstrap F1 difference and interval, and whether each
  was met; the Holm-adjusted secondary p values); seconds per arm from `judgements.json`. No item id, no item text, no reply, no
  refusal reason by kind (those stay in the full report).
- `_handoff\CCAUSAL_DONE.json`: status word and time only.

## 5. Forecast for role C

Judging 1,464 replies and scoring are seconds of Python; about 20 minutes of one role session for
the checks and the report. No rented machine, no cost.
