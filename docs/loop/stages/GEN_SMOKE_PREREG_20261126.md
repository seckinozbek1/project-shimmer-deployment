# Pre-registration: generation smoke, 6 items, small calls (26 November 2026)

Decision ids: D-999 (Seckin 20:44, G-20261126-2120), G-20261126-2109 (OLMo stays), G-20261126-2125 (the measures checklist), D-1000 (licence), D-1002 and D-1007 (one smoke, then the Claude API). Written before any paid step and before any small-calls reply exists. Status: FINAL (27 November 2026, 00:3x, before any smoke step). Bound code: the merge commit 4a022e06 of wed/gen-small-calls f30a811b after its rented check (D-1006). The smoke runs from the lead commit that carries this final text.

## What is measured
- Generator: allenai/OLMo-2-1124-7B-Instruct, the pinned weights already on the rented file system, the decoding policy unchanged (greedy), `generation.call_mode` "small_calls".
- Set: the first 6 items of gen_trial_1 in its recorded order (the development set of attempts 1 to 4). They are development items, seen before, so this is development iteration, not an independent result.
- Two measures, both computed by Python:
  1. Field-level first pass: the share of expected fields that pass their own checks on the first call, before any retry. The fields and checks are those of reply_problems in tools/neg_synth.py. Expected fields come from each card's structure view.
  2. Item assembly: the number of the 6 items whose assembled reply passes reply_problems with no problem code, after at most one retry per field.
- Also recorded, not measured against a target: retries by kind, calls refused by the token limit, calls at their allowance, and five-word copies of a worked example.

## Stop rule (written now and not changed after the run)
- The earlier figure on the nearest measure: attempt 4 (one call per item, the old prompt) had 218 of 992 expected fields passing = 0.220. That was a lenient offline re-read with a chars/4 token estimate (role S GEN4F, D-999 progress note), so it is not the same measure as this smoke's field-level first pass. It is shown beside the 0.80 line only for reference.
- A field-level first pass under 0.80, or fewer than 3 of 6 items assembled after one retry per field, is a miss. On a miss, OLMo-2 ends as the generator for this beta, and generation goes straight to the Claude API with no second OLMo smoke (D-1007, Seckin 23:47; this replaces D-1003's two tries).
- Staged inside one rental: item 1 runs first and its counts are read. A sealing failure, a preflight failure (context length not 4,096, or the prompt start check failing), or a refusal on item 1 stops the run before the other five items.
- Above the stop line, a full-set generation needs its own pre-registration. It is not started from this one.
- The Claude API step (D-1002, D-1007) starts only after two blind Opus agents confirm its conditions and after its own pre-registration is written. The conditions: a Claude model different from the cloud reference and the annotators; every item labelled synthetic, with the model named; LIMITATIONS and the pre-registration state that generation, annotation and the cloud reference are all Claude-family (the OLMo annotator is parked for other jobs); a priced run, each step under 5 USD; the Batch API where it fits; the Platform monthly limit and the money floor kept.
- The smoke launch, and every API launch after it, is approved by two blind Opus agents, with the money line read first.

## What does not change
- Attempt 4's 0 of 24 = 0.00 against the pre-registered 0.70 stays on record. This smoke uses a different measure and a different call design, recorded as a change with its reason (D-999): the old measure was all-or-nothing over 40 to 90 fields, and the old design put a whole item in one call.
- The 0.70 item-level threshold of BETA_PREREG.md sections 5 and 7 is not reused here and is not lowered. Any future full-set item-level reading reports it beside 0.70.

## Money
- About 1.5 to 2.5 USD for the smoke, plus the re-seal of the changed bound files, one paid step under 5 USD. The money line is read from the reaper before the launch and written into DECISIONS. The floor holds.

## Bound code (hashes over LF bytes, filled 26 Nov 2026 23:4x before any smoke step)
- Code commit: f30a811b87421677a656d929edffd43dd860a41b (wed/gen-small-calls), merged into the lead branch as 4a022e06 after its rented check (D-1006: 62 PASS, the 11 known reds only). The files below are byte-identical at 4a022e06.
  - tools/neg_synth.py: f19d2a4b9b8738a55976b32dcb98f344b1d213fb7a71c6ea345d81cd7902d75f
  - tools/neg_synth_small.py: 8adc636ff7003fc9aed8092e651bbf6aa55a77659f02ef56a4eb32f4ab270041
  - tools/neg_synth_gen.py: e470ecc66f949cbe0ee59f1636e0690c9a0abb8b037c63bee036f0b11cc828f2
  - benchmark/baselines/neg_synth_gen_pass.py: 5cf1e3067cd855c9177de51760033bf5f6b6e32ed76c7e9959844b6d4d260eda
  - config/neg_synth.json: 8658154b8ed2d4c62484f5517108fb1dc078655060767e7776e6996a62b5bd6c
  - config/neg_synth_small_calls.json: a0900b603701ceefee0f114861898301c2e39935b3e0c2f052566a5139eef291
  - config/neg_synth_generator.json: 945d9193c7e7a62c052c75f9fdbd6c901909d3c22055848efaafa919be24da6f
- The 6 cards: the card digest (cards_sha256) and the folder digest (folder_cards_sha256) are printed by build-pass when the stage files are built. They are recorded in the launch folder's build_summary.json and copied into DECISIONS before the seal.
- Change from the draft, made before any launch: the staged smoke runs as two bundles (stage first: item 1; stage rest: items 2 to 6), sealed in one seal job and launched one after the other, because one bundle seals one prompts file. The stop checks after item 1 are unchanged.
