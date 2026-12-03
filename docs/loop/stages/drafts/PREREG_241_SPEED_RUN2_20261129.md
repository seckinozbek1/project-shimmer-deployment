# DRAFT: pre-registration, #241 speed run 2 (beta row 43), 29 November 2026

Status: DRAFT, written by a helper for the lead before any seal, request or run of run 2. No figure of run 2 exists.
The lead commits it as final (hash recorded) before the seal request, or drops it.

## What runs

- Folder: external/s05/V105_speed2_M0 (README.txt there). Commit 9843a6de (lead/night-20261119), sealed alone.
- Speed switches as config/speed_switches.json declares them at 9843a6de: all off (controller_overlap,
  image_layers_default, cached_constraint_mask false; image_env_manifest null).
- Partner: run 1, external/s05/V105_speed_M0 at f1d58f93 (RESULT_20261123.md), same items, machine and method.

## Target and measure (carried unchanged from run 1's own file, external/s05/V105_speed_M0/measurement.json)

Nothing here is new. Each line is run 1's field, word for word.

- items: "development set only, never the final test (order 102): the REFPAIR reference set machine-reference-v1
  (config/factor_record.json reference_set, D-S82): contradoc_0436316e6bb3 (item_set 86463460a1314703),
  scitab_09b24267b75a (4fafd5e4e01ad2d7) and contradoc_01015e47de8a (bfd2943619d926ee) [...] each run twice (r1, r2)
  = six entries, in one launch; the same six entries in every move. No sealed or test material, no answer key staged."
- machine: "gpu_1x_a10, us-east-1, every move (launch_time_split.py compare and factor_record.attribute
  require_machine_pair refuse any other pairing)"
- pairing: "paired by reference entry and repeat index (same entry r1 with r1, r2 with r2); a saving is credited to a
  change only when its pair differs in that change alone (FACTORS-A), else one joint row"
- reading: "py -3.12 -X utf8 tools/launch_time_split.py split <session> --out <session>/time_split.json; compare
  against the isolating partner; tools/factor_record.py compare and attribute"
- speed_metrics: "billed seconds per entry, workload seconds per entry, setup / between-entry / tail seconds,
  generation seconds per output token, prefill seconds per 1,000 input tokens"
- noise: "the r1/r2 spread within one move is the run-to-run noise floor (VERIFIER variance, SPEED_PLAN_V1 1.2 item
  3); a saving smaller than that spread is reported as inconclusive, not as a gain. n=6 gives a direction and a size,
  not a significance claim."
- bar: "none: a baseline. It must pass execution integrity on all six entries, or it is rerun before M4 is read."

## What the comparison with run 1 can and cannot say (stated before any figure)

- Run 2 and run 1 differ in the commit; with every switch off, the change in each metric is attributed by
  factor_record.compare to the factors that differ, as one joint row when more than one differs. It is not credited to
  any speed switch.
- A cross-type pair is refused; a run on any machine other than gpu_1x_a10 in us-east-1 is not read beside run 1.
- Run 1 ran beside another rented machine (B8, D-952) during its boot and setup; that is recorded as a difference in
  conditions, not as a factor.
- A failed or stopped try is read into no figure.

## Cost (tools/loop/step_cost.py, inventory 29 Nov 08:01 UTC)

Seal 0.87 USD (cap 1.30), run 2.60 USD (cap 3.90), each under the 5 USD per-step pre-approval.
