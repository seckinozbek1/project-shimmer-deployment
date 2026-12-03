# Pre-registration: generation through the Claude API, gen_trial_1, first step of 6 items (27 November 2026)

Status: SUPERSEDED (27 Nov 2026, 08:38, D-1021) by docs/loop/stages/GEN_API_V2_PREREG_20261127.md. No launch binds to this file. Former status: DRAFT. It would have become FINAL only when all of these hold: the fix branch wed/gen-api-fix has passed its rented check (D-1012) and is merged; the bound commit and the code hashes below are filled in; the registry's annotator list is filled; and this file is committed. It is written before any reply of this generator exists. Nothing in it is changed after a reply exists. A later change is a new dated file.

Decision ids: D-1002 (the conditions), D-1003 (the OLMo annotator parked), D-1007 (one OLMo smoke; a miss goes straight to the API), D-1009 (the smoke miss and its figures), D-1010 and D-1011 (the unpaid fix first; the plan and its binding changes), D-1012 (the rented check), D-1013 (the model split).

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles NEG_SYNTH_API_GENERATOR; a bare alias; the live model id is read from the provider and recorded per call, beside the served id). Decoding: the provider's default, recorded in the run. No seed is sent, and the record says so.
- Mode: small calls (config/neg_synth_small_calls.json at the bound commit), including the separate revision call, whose first k words Python takes from its wording, with k = 4 + round(mid x (N - 4)) and mid the centre of revision_share_band.
- Set: gen_trial_1, the first 6 items in recorded order, the same 6 development items as the OLMo smoke (seen before). The remaining 18 items are a later step with its own go.
- Runs on: the laptop, as a paid API step in the cloud-reference pattern (intent line with cap, close line, key_source). It starts only after the operator's own approval line under the FOR_SECKIN SORU heading of 27 Nov (D-1011). The key is loaded in-process, never printed, logged or recorded.

## What is measured (Python only, the same two measures as the smoke, with their changed meaning stated)
1. Field-level first pass: the share of expected fields that pass their own checks on the first call of their kind, before any retry. Changed from the smoke: in small-calls mode the validator now masks only a slot whose own wording or revision is empty, so this figure is NOT comparable to the smoke's 0.8692, which is an upper bound. revision_share now names only the revision field, and the field count changes with the separate revision call.
2. Item assembly: the number of items whose assembled reply passes reply_problems with no problem code, after at most one retry per field. More retries are expected than in the smoke, because the unmasked list now reaches the retry units.
- Also recorded, not measured against a target: retries by kind, calls at their allowance, five-word copies of a worked example, tokens and cost per call, the served model id.

## Stop lines (the smoke's, unchanged)
- A field-level first pass under 0.80, or fewer than 3 of 6 items assembled, is a miss. On a miss the Claude generator ends for this beta and the result goes to the operator. There is no second generator and no relaxing of the line.
- A refusal, a cost above the step's cap, a model id that cannot be resolved live, or a deprecated model stops the run.
- The smoke's verdict and figures are never recomputed under the new code. The 0.70 item-level threshold of BETA_PREREG.md is not reused and not lowered. Attempt 4's 0 of 24 and the smoke's 0 of 6 stay on record beside this figure.
- No "passed", "met" or "beat" wording: the figure is reported beside 0.80 and 3 of 6, and beside the smoke's figures.

## Conditions (D-1002, D-1013)
- The generator differs from the cloud reference (claude-opus-4-8, registry LEGAL_ANALYST, benchmark/baselines/cloud_reference.py SEAT_AGENT) and from both annotators. The guard (check_generator mode api) refuses otherwise.
- Annotators for the two blind labelling rounds: claude-opus-4-8 and claude-haiku-4-5, the same pair in both rounds. They are written into the registry's annotator list before generation. If the rounds run as agent sessions, each label records its real model id.
- Every item is labelled synthetic with its generator model named; every label carries its annotator model.
- Family overlap, stated plainly: generation, annotation and the cloud reference are all Claude-family; the OLMo annotator is parked (D-1003). One annotator (Opus) is the cloud reference's own model, so agreement and any ranking against the cloud reference may be inflated by shared style and self-preference; such comparisons are indicators only. Both rounds use the same pair, so the rounds are not independent in model. Use: development, validation and pilots only, never the final test.
- Money: priced first (about 0.25 to 0.76 USD for 6 items synchronously; the Batch API does not fit, because each call depends on the reply before it); the step under 5 USD with its own cap; inside the API ceiling of the spend store (D-453) and also subtracted from the 510 line in DECISIONS (D-1002); the Platform monthly limit (about 90 USD left until 1 December); above the money floor; the money line read first.

## Bound files (filled at FINAL)
- Bound commit: TO_FILL (the merge of wed/gen-api-fix after D-1012).
- SHA-256 (LF bytes) of tools/neg_synth.py, tools/neg_synth_small.py, tools/neg_synth_api.py, tools/neg_synth_gen.py, config/neg_synth.json, config/neg_synth_small_calls.json, config/agent_registry.json: TO_FILL.
- Card folder digest and the 6 cards' digest: the smoke's, 8a8a44717b546a83c237771f53bfdc1903c3cbe6090ca3602038e7e318e09ae2 (folder, 48 cards), first b0c94f4a36143bbf8d84cd693dffcdd433afe51494032bf1d96fa5ad0416b2fa and rest 8bb2070ce298e041c616c2518326870b86c50433e1c0806499dbc9e93d0d35c0, re-read by role S before the run (TO_CONFIRM).

## LIMITATIONS line (README_SHORT_REPORT.md and the beta report)
"Synthetic negotiation items were generated by a Claude model (named per item), labelled by Claude annotators, and the cloud reference is also a Claude model, one of the annotators sharing its model; generator, annotators and reference share a model family, so agreement and any ranking against the cloud reference may be inflated by shared style and self-preference. The OLMo annotator was not used in the key check. These items are used for development, validation and pilots only, never as the final test."
