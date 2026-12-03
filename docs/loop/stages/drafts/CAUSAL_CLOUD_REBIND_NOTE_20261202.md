# Causal cloud read: re-bind note for the runner pin, and one block (DRAFT, 2 December 2026 17:52 +0300)

Written by a lead helper. A draft, not a registration. The registration
`docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md` (lane/causal-beta c5c18f93, merged e8ae2648) is a
committed pre-registration and is NOT edited; this note sits beside it in `drafts/` until the lead adopts it
under a decision number. Nothing was launched, placed, started or pushed; the spend store was read only.

## 1. What the causal cloud read runs

- Runner: `benchmark/baselines/causal_probe_cloud.py run` (imports `causal_probe` and `cloud_reference`, nothing
  else of the cloud tools; it does not import `cloud_reference_b1.py`).
- Prompts: role B's 294-question subset file `causal_cloud_b1_subset.json` (CLadder 144: 48 per rung; Corr2Cause
  development split 150: 25 per class), one B1-form prompt each, file order alternating the two sets
  (registration (b)). Its SHA-256 is recorded by role B in `CAUSAL_CLOUD_SUBSET_MANIFEST.json` before any reply.
- Model: the registry's cloud reference seat (`cloud_reference.SEAT_AGENT`), resolved live; temperature 0;
  allowance 2,048; no retry (`causal_probe_cloud.json`).
- Parts: four passes in one folder, cap 4.99 USD each, `--chunk-prompts 74` (part 4 asks the last 72), 19.96 USD
  in caps, 17.64 USD worst case, about 3.5 USD expected (registration (f)).
- Who: role R from its own detached worktree, per `docs/loop/stages/drafts/REQUEST_ROLE_R_CAUSAL_CLOUD.md`
  (H17: the lead holds no sealed prompts, so this is not a lead-run laptop command like SEM-TAB's). No start file
  for it exists yet under `docs/loop/private/role_starts/` or `external/s05/`.

## 2. What "3177ff94" is and what moved

`3177ff94` is not a commit. It is the git blob id of `benchmark/baselines/cloud_reference.py` at c5c18f93, the
row in registration (e) (SHA-256 LF `11a8ea21...`). The plan's section 9 table carried the same file.

Since c5c18f93 only two cloud runner files changed (`git diff --stat c5c18f93 HEAD`):

| File | Change | Commit | Binds the causal read? |
|---|---|---|---|
| `cloud_reference.py` | 31 lines: `check_approval` also accepts `Onay: kural 4, D-<n> (<time>)`; exactly one of the two lines under the heading; returns `approval_form`; docstring and `LEAD_ATTESTED` text | 30cde59b | Yes, by digest only. No change to prompts, model resolution, prices, decoding, caps, chunk rule, spend store or scoring. |
| `cloud_reference_b1.py` | 11 lines: negotiation form writes `stop_reasons.json` and `at_allowance` | 73e5f715 (merge 849e4cc2) | No: not imported by the causal runner, not in registration (e), not in plan section 9. |

Unchanged since c5c18f93: `causal_probe_cloud.py`, `causal_probe_cloud.json`, `causal_probe_cloud_budget.json`,
`causal_probe.py`, `causal_probe_prompt.json`, `b1_prompt.json`, `cloud_reference_prices.json`,
`tools/loop/cloud_reference_spend.py`, `tools/loop/shared_paths.py`, `scripts/agent_wrapper.py`. At HEAD 849e4cc2
11 of the 12 (e) rows match blob and SHA-256; the twelfth is `cloud_reference.py` (blob `28e6a8ea...`, SHA-256 LF
`018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41`). All 35 rows of the plan's section 9 table hold
at HEAD (and at 6ae0a04f against that commit's own table); `scripts/causal_probe_checks.py` ends PASS, 34 proofs,
at HEAD.

The runner re-bind is already recorded: plan section 9 row re-pinned at 6ae0a04f (ae1a6178), the R request draft
re-bound to 6ae0a04f with either approval line accepted (Note 14:51, D-1190). Moving the code store from 6ae0a04f
to the lead tip changes nothing the registration binds; the only other plan row that moved since 6ae0a04f is
`scripts/pipeline.py` (6a75d2d4, Phase B), which the table already carries at the tip.

## 3. The block: the arm's own credit ceiling is below the store's spend

`causal_probe_cloud.credit_ceiling` refuses any `--total-usd` above `causal_probe_cloud_budget.json`'s
`total_usd`, which is still 61.69 (D-S106 item 3, Seckin's 9 November credit). Each part's check then needs
`cap <= total_usd - store spent - open caps`. The store today (read only, 17:50): spent 88.44 USD, open caps 36.86
USD (15 intents with no close line: 14 neg-synth labelling at 2.49, 1 generation at 2.00, from 27 Nov and 1 Dec).
So at most 61.69 - 88.44 - 36.86 = -63.61 USD is left, and every part stops before any request ("The cap 4.99 USD
passes what is left of the credit"), at any commit. The runner re-bind does not fix this.

Proposed fix (not made by this helper; a bound file, so the lead decides and commits it):

- `benchmark/baselines/causal_probe_cloud_budget.json`: `total_usd` 61.69 to 160.00, `source` "D-1130 (API
  ceiling 160 in the spend store, within the 750 hard limit, rule 4)", note rewritten to say the API ceiling
  replaces the 9 November credit. It changes no prompt, model, decoding, cap or score; it changes one digest in
  registration (e) and in plan section 9, so the plan row is re-pinned in the same commit (as ae1a6178 did) and
  `causal_probe_checks.py` re-run.
- `--total-usd` then follows the runner's real arithmetic: store spent plus open caps at placement plus 20.00,
  not above 160 (today 88.44 + 36.86 + 20.00 = 145.30). Registration (f)'s note "spent + 20.00, not above 61.69"
  omits the open caps; with them left open the stated formula would refuse part 1 (108.44 - 125.30 < 4.99). The
  20 USD limit stays held by the four caps of 4.99 and by the approval heading, as (f) says.
- Alternative without a code change: close or hand back the 15 stale intents first. That alone does not help:
  the closed spend 88.44 is already above 61.69.

## 4. The FOR_SECKIN heading (lead writes it; never "Seckin: evet")

One heading for the four parts (a resume of one run, D-401 item 3a), placed once in
`docs/loop/private/FOR_SECKIN.md`, its time from the clock when written:

    ## 2026-12-02 HH:MM +0300: ONAY causal cloud read (CLadder 144 + Corr2Cause 150, 294 prompts, 4 parts x cap 4.99)
    Onay: kural 4, D-<n> (HH:MM)
    Nedensel bulut okuması: kayıttaki bulut referans modeli (canlı çözülür), soru başına bir B1 istemi, 294 soru.
    Dört parça, her biri en çok 4,99 dolar; toplam tavan 19,96 dolar, en kötü durum 17,64, beklenen yaklaşık 3,5.
    Sınır 20 dolar (G-20261130-1329). Soruların metni sağlayıcıya gider (D-S35, D-S102 madde 2).

`D-<n>` is the decision the lead writes for this run (rule 4: spend within the 750 hard limit approved, never
asked). The runner reads only the heading line and the one `Onay: kural 4, D-<n> (HH:MM)` line; the Turkish lines
are for Seckin and match neither line form. `--seckin-approved` is the text after the time:
`ONAY causal cloud read (CLadder 144 + Corr2Cause 150, 294 prompts, 4 parts x cap 4.99)`.

## 5. Launch commands (role R, its worktree of the bound commit, after section 3 is fixed)

Bound commit: the lead commit that carries the budget change and its plan row (it descends from 849e4cc2).
Adopted by D-1216 (17:54): that commit is `e0f72699e15f982932abdc4c383fc1bdec9227f5` (budget file blob 9cc9ceff,
SHA-256 LF 1385fa0c...; all 35 plan rows hold; causal_probe_checks PASS 34 proofs); the R request draft carries it. The R
request's section 0 bundle, ref name and commit id are rebuilt for it at placement. From `R\code\`, part 1:

    py -3.12 -I benchmark/baselines/causal_probe_cloud.py run --prompts <_xfer\B_to_R\causal_cloud_b1_subset.json> --out <R>\cloud_causal_subset --cap-usd 4.99 --total-usd <spent + open caps at placement + 20.00, not above 160> --input-per-mtok 5 --output-per-mtok 25 --prices-source "https://platform.claude.com/docs/en/about-claude/pricing, 2026-11-09" --deprecation-checked "https://platform.claude.com/docs/en/about-claude/model-deprecations, <that day>, not deprecated" --seckin-approved "ONAY causal cloud read (CLadder 144 + Corr2Cause 150, 294 prompts, 4 parts x cap 4.99)" --chunk-prompts 74

Parts 2, 3 and 4: the same line in the same folder, each after the previous `cloud_pass.json` is written and its
close line is in the store. Same heading, same `--total-usd`. A stop is repeated once as written; caps and chunk
never raised. Exit 3 is "stopped before any request".

## 6. API room (read only, 17:50)

| | USD |
|---|---|
| Ceiling (D-1130) / warning | 160.00 / 150.00 |
| Closed spend | 88.44 |
| Open caps (15 stale-looking intents) | 36.86 |
| Part 1 at cap | 4.99, total 130.29, `api_room` ok |
| All four parts at caps, in turn | 19.96, total 145.26, under the 150 warning |

Other API work planned the same evening (attempt 4's cloud arm) shares the same ceiling; it fits beside this read
while the four parts stay at caps (145.26 + its own cap must stay at or below 160).

## 7. Still open before the read can start

1. Section 3: the budget file change and its plan row, under a decision.
2. Role B's subset file and manifest (`BCAUSAL_DONE.json` DONE, role V's sample check clean): `start_b_causal_prompts.cmd`
   shows no `.started` or `.exit` beside it in `role_starts`; the lead confirms from the hand-back.
3. The R request's `<LEAD: STORE ARRANGEMENT>`: R's tree must reach the main checkout's spend store and
   FOR_SECKIN.md (`SHIMMER_MAIN_CHECKOUT` set in R's start file, no command prefix), else the first command refuses.
4. The bundle rebuilt at the new bound commit, its size and SHA-256 filled; the R request's re-bind paragraph
   updated to that commit and to the budget row.
5. The FOR_SECKIN heading and its one rule 4 line (section 4), and a role R start file through role_starter.py.
