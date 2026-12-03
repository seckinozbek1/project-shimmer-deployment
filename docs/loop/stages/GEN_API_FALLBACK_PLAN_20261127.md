# Claude API generation fallback plan (27 November 2026)

DRAFT, unpaid, used only if the OLMo smoke misses (D-1007).

Decision ids: D-1002 (conditions), D-1003 (OLMo annotator parked in the API case), D-1007 (one OLMo smoke, a miss goes straight to the API), D-1008 (smoke launch). This file makes no API call and edits no config. Nothing here starts until two blind Opus agents confirm the conditions and the dated pre-registration of section 4 is written and final.

## 1. Which registry role or alias generates

What the repository shows (config/agent_registry.json, config/pricing.json, docs/loop/stages/NEGOTIATION_MEASUREMENT_PLAN.md, BETA_PREREG.md):
- Cloud reference model: `claude-opus-4-8` (NEGOTIATION_MEASUREMENT_PLAN.md sections on the cloud reference). It is also the registry's model for the analysis and editorial roles.
- Label annotators: two blind labelling rounds, "two different Claude models each", run as agent sessions with Opus agents settling open items (BETA_PREREG.md). Their model aliases are not in agent_registry.json, so the registry cannot prove they differ from a generator alias. Confirm the two annotator models from the annotation records before any launch.
- Aliases registered for claude_api: `claude-sonnet-4-6` (content production, organisation) and `claude-haiku-4-5` (style, organisation, analysis), besides `claude-opus-4-8`.
- No registered role is a synthetic-negotiation generator. None exists for it today.

Proposal (not applied): add one registry role, for example NEG_SYNTH_GENERATOR, backend claude_api, with a bare alias, never a dated snapshot, resolved live from the provider (CLAUDE.md hard rule). Candidate choice:
- Not Opus: it is the cloud reference.
- Sonnet or Haiku are the only registered distinct aliases. If the annotators are Opus plus one of them, the generator must be the other. If the annotators are Opus and Sonnet, only Haiku is distinct, and Haiku writes weaker prose, so the smoke result and the structure checks (reply_problems) decide whether it passes, not the model's name.
- Recommended order: Sonnet if no annotator used it, otherwise Haiku. If both are annotators, a further Claude alias read live from the provider is needed, and that is a proposal to the operator, not a decision here.
The registry change is a separate commit with its own gate run. Until then the generator alias stays TO_FILL.

## 2. Call design

- Reuse the small-calls mode: tools/neg_synth_small.py and config/neg_synth_small_calls.json (schema neg-synth-small-calls-v1). One call writes one small thing, answers in plain labelled lines (TITLE, TEXT, LEAD-IN, WORDING, REVISION, IN FAVOUR, AGAINST, FIRM LIMIT, ACCEPTING), Python maps answers to slots by order, retries per field by kind (retry_reasons). Call types: titles, agreed, article, statement, retry.
- Output allowance per call is words times tokens_per_word plus labels plus margin; for the API the same allowance applies, with the 3,500-token context limit and the 4,096 position-embedding check being OLMo-specific and skipped.
- Does the existing API agent path support the Batch API? No. Grep of scripts/ and tools/ for `messages.batches`, `/batches`, `batch_api` and "Batch API" finds nothing. The API calls sit in scripts/agent_wrapper.py and scripts/model_registry.py (synchronous messages.create). Using the Batch API needs a new, small submit-and-collect wrapper, which is a code change, bound-file implications to be checked, and its own proof on a mock. Dependent steps (the retry call needs the first reply; the article call needs the title) mean batching works per stage: one batch for all titles, one for all agreed texts and articles, one for all statements, one for retries. The first 6-item step is cheap enough to run synchronously.
- Items carry the label "synthetic" and the generator's model name (resolved live) in their record.
- Every call is written as one reply record (REPLIES-A) and priced by scripts/cost_tracker.py from config/pricing.json.

## 3. Price table

Source of prices: config/pricing.json (as_of 2026-09-03, list prices per million tokens): Opus 5.00 in / 25.00 out; Sonnet 3.00 / 15.00; Haiku 1.00 / 5.00. The file says to verify against the provider's live page before billing: TO_FILL, confirm live before launch. The Batch API discount is not in the repository; the figures below assume 50 percent of the synchronous price and that rate is TO_FILL from the provider's live page.

Assumptions: 20 calls an item, 600 input and 300 output tokens a call. 6 items = 120 calls = 72,000 in, 36,000 out. 24 items = 480 calls = 288,000 in, 144,000 out. USD, before any retry margin.

| Generator alias | 6 items, sync | 6 items, batch (50 percent) | 24 items, sync | 24 items, batch (50 percent) |
|---|---|---|---|---|
| Haiku 1/5 | 0.25 | 0.13 | 1.01 | 0.50 |
| Sonnet 3/15 | 0.76 | 0.38 | 3.02 | 1.51 |
| Opus 5/25 (reference only, not allowed) | 1.26 | 0.63 | 5.04 | 2.52 |

Against the lines:
- Step limit 5 USD: every allowed row is under it. A 24-item run in one step is under 5 USD for Haiku and Sonnet, sync or batch; with a 1.5 times retry margin Sonnet sync is 4.54, still under. Opus would pass 5 USD at 24 items sync (not allowed anyway).
- Cap: spend counts inside 510 USD from the 197 USD baseline; reaper about 419.3 now, about 90 left after the 2 USD margin, minus the smoke's roughly 3.3 USD.
- Platform monthly limit 100 USD, about 90 left until 1 December: the whole API plan (6 plus 24 items, Sonnet sync, about 3.8 USD, about 5.7 with margin) is far inside it.
- Money floor about 70.5 to 73.9: after the smoke about 13.5 to 16.9 USD remain above it; the plan uses at most about 6 USD. The money line is read from the reaper before every step and written into DECISIONS.
- Plan: step A, 6 items sync (0.25 to 0.76 USD); read counts; step B, the other 18 items (batch if the wrapper exists, else sync, under 5 USD either way). Each step approved by two blind Opus agents.

## 4. Dated pre-registration text (to be copied into its own file, dated at writing, before any API call)

### Pre-registration: generation through the Claude API, gen_trial_1 (DATE)

Decision ids: D-1002, D-1003, D-1007, the OLMo smoke result (smoke miss recorded with its figures), D-1008. Written before any API call and before any reply of this generator exists. Status: DRAFT until the two blind Opus agents confirm the conditions.

What is measured:
- Generator: the registry alias NEG_SYNTH_GENERATOR (alias TO_FILL, model id read live and recorded), small-calls mode, decoding as the provider default recorded in the run.
- Set: the full gen_trial_1 set of 24 items, first step the first 6 in recorded order. The first 6 are development items seen before.
- Two measures, both computed by Python, identical to the smoke:
  1. Field-level first pass: the share of expected fields that pass their own checks on the first call, before any retry (reply_problems in tools/neg_synth.py; expected fields from each card's structure view).
  2. Item assembly: the number of items whose assembled reply passes reply_problems with no problem code after at most one retry per field.
- Also recorded, not measured against a target: retries by kind, calls at their allowance, five-word copies of a worked example, tokens and cost per call.

Stop lines (the smoke's, unchanged and not changed after the run):
- A field-level first pass under 0.80, or fewer than half of the items assembled after one retry per field (3 of 6 in the first step), is a miss. On a miss the Claude generator ends for this beta and the result goes to the operator; there is no second generator and no relaxing of the line.
- Staged: the first step's counts are read before the remaining 18 items. A refusal, a cost above the step's price or a model id that cannot be resolved live stops the run.
- The 0.70 item-level threshold of BETA_PREREG.md sections 5 and 7 is not reused and not lowered; any full-set reading reports it beside 0.70. Attempt 4's 0 of 24 stays on record.

Conditions (D-1002, D-1003, D-1007):
- The generator model differs from the cloud reference model (claude-opus-4-8) and from both label annotators' models (named from the annotation records at writing).
- Every item is labelled synthetic with the generator's model named.
- Family overlap, stated plainly: generation, annotation and the cloud reference are all Claude-family. The OLMo annotator is parked for other jobs and is not in this benchmark's key check. Agreement between generated items and Claude annotators, and the system's standing against the cloud reference, may be inflated by shared family style and self-preference; the result is read as development and pilot evidence, never as an independent final result.
- Targets are those above, fixed before generation. The run is priced first (section 3), each step under 5 USD, the Batch API used where the wrapper exists and fits, spend inside the 510 USD cap, under the Platform monthly limit of 100 USD, above the money floor, the money line read first, two blind Opus agents approving each launch.

LIMITATIONS line to add (README_SHORT_REPORT.md and the beta report):
"Synthetic negotiation items were generated by a Claude model (named per item), labelled by Claude annotators, and the cloud reference is also a Claude model; generator, annotators and reference share a model family, so agreement and any ranking against the cloud reference may be inflated by shared style and self-preference. The OLMo annotator was not used in the key check. These items are used for development, validation and pilots only, never as the final test."

## What this plan does not do
No API call, no key read, no config edit, no code change, no spend. The two proposals (registry role, Batch API wrapper) are for the operator to approve separately.
