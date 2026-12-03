# Close path for a killed GEN_API1 intent (28 November 2026)

Status: built and tested on fakes only (D-1049 item 1, D-1050, D-1052). It has not been run against the real spend store. It is run once, by the lead, when the provider's usage reading for the killed retry is in hand. Code reviews (Opus and Sonnet, D-1052) are still to come.

## Why it exists
The GEN_API1 retry (intent gen-api1-v2-c101729b5b77, cap 2.00 USD) made 251 API calls and was then killed by role S's session harness (D-1048). Its finally block never ran, so there is no close line and the spend lines file is empty. measure counted the intent at its cap. lead_steps.py close cannot book this case: a clean close needs exactly one close line, and an unclean close refuses while a hand-back exists. The intent stays open, counted at its cap, until the provider reading. It is booked once, with that reading (D-1050).

## What it is
- external/s05/GEN_API2/close_killed.py, LF SHA-256 fa76c5c96cc6e3f44014417893d4efe1febadd67094b16ad245413ed074c0231
- external/s05/GEN_API2/test_close_killed.py (fakes only), LF SHA-256 87c7a8d2c60a1c520abd51408ab63f514dc8220a7f6f82afdbd0b2efd8913dc1

It is a separate script with its own hash. It touches neither GEN_API1's lead_steps.py nor GEN_API2's. It names GEN_API1's paths explicitly and reads them only:
- external/s05/GEN_API1/run_values.json: intent_run_id, approval_heading and to_lead_dir;
- in to_lead_dir, by exact name only: S_GEN_API1_V2_HANDBACK.json and S_GEN_API1_V2_SPEND_LINES.jsonl.

The bound modules (neg_synth_api, cloud_reference_spend) come through GEN_API1's own lead_steps.py `_bound()`. That cuts the bound commit from the main repository into a temp tree after the pre-registration and file checks. Nothing of role S's clone is opened, and no bytecode is written into GEN_API1. No key is read and no provider is called.

## The checks (all must hold, else nothing is booked)
- intent_run_id in run_values is a run id, and equals the hand-back's run_id and intent_run_id.
- The hand-back's approval_heading equals run_values' approval_heading. The intent line in the store names the same heading.
- The spend lines file exists, is a regular file and is empty (SHA-256 of no bytes, e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855). The hand-back's spend_lines_sha256 is that same value.
- The hand-back says measure.measurement false, spend_lines 0, closed_in_run_spend_file false and complete false. Its api_calls is above 0, and its spent_usd equals the intent's cap.
- The real store holds exactly one intent line for the run id, of kind neg-synth-api-generation with a cap, and no close line or other spend line for it.
- `--provider-usd <figure>` is given: a finite figure at or above 0.

## What it books
One close line, built by neg_synth_api.close_line(run_id, figure, key source, heading, model, complete false), appended under the store lock. The store checks are made again under the lock. The line also carries closed_by, spent_is (the provider's usage reading) and handback_api_calls. A figure above the cap is appended with over_cap true and cap_usd, and flagged at the top of FOR_SECKIN.md under its title line. The spend is real, so it is never refused and never left unbooked. `--dry-run` makes every check and prints the line it would book, without taking the lock and without writing anything.

    py -3.12 -X utf8 external/s05/GEN_API2/close_killed.py --provider-usd <figure> --dry-run
    py -3.12 -X utf8 external/s05/GEN_API2/close_killed.py --provider-usd <figure>

## Tests (fakes only)
test_close_killed.py patches REAL_STORE, FOR_SECKIN and GEN_API1's run_values.json to temp files, uses a temp hand-back folder, and imports the bound modules from the bound worktree instead of `_bound()`. A guard stops the proof if any spend store write or lock falls outside the temp folder. Result: PASS 43 of 43 (28 Nov 2026, py -3.12 -X utf8, KMP_DUPLICATE_LIB_OK=TRUE). The proofs:
- the dry run prints the line and writes nothing, including over the cap;
- a figure under the cap and one equal to it are booked once without over_cap, and the store then counts the figure, not the cap, with no open run;
- a second close is refused;
- a figure above the cap is booked with over_cap and the cap and flagged at the top of FOR_SECKIN.md, and the only files written are the temp store, its lock and the temp FOR_SECKIN.md;
- each refusal leaves the store, FOR_SECKIN.md and the lock unchanged. Refusals tested: no figure, a negative, NaN or infinite figure; a run id mismatch (hand-back run_id, intent_run_id, run file); run file values TO_FILL; a heading mismatch (hand-back, intent line); a missing or non-empty lines file; a wrong spend_lines_sha256; measurement true or absent; spend_lines 1 or false; closed_in_run_spend_file true; complete true; api_calls 0 or absent; spent_usd not the cap; no hand-back; no intent, two intents, an intent closed already (also in a dry run), another kind, no cap; a held store lock (left in place);
- the command line needs `--provider-usd` with a number and refuses unknown flags.

Not covered by these tests: the real `_bound()` import path through GEN_API1's lead_steps.py. Reaching it needs the real hand-back folder, which the builder may not read. The path is GEN_API1's own, and GEN_API1's tests cover it. The first real use is the dry run.
