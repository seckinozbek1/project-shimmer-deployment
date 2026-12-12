# The small live negotiation simulation: plan (10 December 2026)

Issue #373, the beta's first job (D-1432), in the small form of D-1241. Plan and code only: RunPod not called, nothing spent. The paid run needs the owner's yes. The pass line is in `NEG_SIMULATION_PREREG_DRAFT_20261210.md`.

## 1. A session

One invented negotiation: two neighbourhood associations share a hall; four proposals are open. Shimmer advises one side, Hillside. A session has three turns. In each turn:

1. Shimmer and the bare model advise Hillside on every proposal.
2. The person reads the advice on one page, then picks what each side says from a list of 14 ready sentences.
3. Those sentences go on record, and the next turn's question is made from them.

| Who | Does |
|---|---|
| The models | Write the advice: accept, reject or counter, why, a quote, a strategy. A second model checks Shimmer's advice |
| Python | Asks; checks quotes; takes the bare model's answer where Shimmer's quote fails; never lets "accept" through on a red line; counts where the sides stand; builds the next turn |
| The person | Plays both sides by hand; starts each paid run |

**On screen** (one page, loads nothing): the advice, each line saying who supplied it; how long it took; the moves; where the sides stand; "an invented scenario, played once; the outcome is shown, not measured". A recorded turn says so.

**Kept:** the scenario, every question, every raw reply in full, the advice, moves, times, and both readers' answers.

## 2. How many

| Run | What |
|---|---|
| 1 | Turn 1. Also the smoke test (RULES rule 32) |
| 2, 3 | Turns 2 and 3 |
| 4 | The showing: turn 1 again, live; turns 2 and 3 from the recording |
| Spare | Only if one fails |

The showing can follow the recording only if the same sentences are picked. The code refuses anything else.

## 3. Cost and time

Estimates. One machine start a turn. The models' work took about 13 minutes for one document in the two single-document Lambda runs of 3 December (767 and 762 seconds, set-up included, Shimmer alone). The bare model adds a few minutes. A new RunPod machine adds 10 to 18 to start and fetch its files.

- **A turn:** 25 to 35 minutes; stopped at 60. **Three turns:** about an hour and a half.

| Card | Expected, 4 runs | Worst, 4 runs | Worst with the spare |
|---|---|---|---|
| RTX A5000, 0.27 USD an hour | 0.6 | 1.28 | 1.60 |
| RTX 3090, 0.50 | 1.2 | 2.28 | 2.85 |
| RTX 4090, 0.89 | 2.1 | 4.04 | 5.05 |

Worst is every run at its 60-minute cap (the model trial's own table). No other model is paid for.

## 4. Where the records disagree

| Subject | Records | Taken |
|---|---|---|
| Money | 10 to 15 USD (D-1241); 7.6 kept (D-1353); 0.3 to 0.4, at most 1.1 (RunPod estimate) | Section 3. The estimate assumed one machine kept running; RunPod's route takes one fixed package a start |
| "First turn live, 5 to 7 minutes" (thin option) | Measured with a warm Lambda machine | Not possible on this route: 25 to 35 |
| Scenario | Thin option: one development card, unseen by the lead, or a card made for the demo | Made for the demo: it uses up no test card, and the owner can read it |
| Form of the advice | Thin option: as shipped, which writes no reasons. D-1415: every answer needs a reason | The setting with reasons, also in the tag (decision 2) |
| The showing in January | Thin option: part of 1.0 | Run 4 can wait |

## 5. The code

`tools/neg_simulation.py`, `tools/neg_simulation_checks.py` (14 checks, mock replies, no model or network) and the scenario, `NEG_SIMULATION_SCENARIO_DRAFT_20261210.json`.

**The tag.** The advice code in today's tree is identical to `v0.9-preview` (commit a53cd941) file by file; `start` checks this and refuses otherwise. The machine gets the tag's own code. The simulation tool is not in the tag: it runs on the laptop.

**Two things found in the preview:**

1. **Red lines.** Python withdraws an "accept" on a red line, but the later step that takes the bare model's answers can put it back. The simulation withdraws it again and counts it. The preview is not changed; this should be an issue.
2. **Quotes.** In the setting with reasons Python fills in quotes before the check reads them, so that check passes almost always and Shimmer's own answer almost always stays. The page counts the quotes the model itself wrote.

## 6. Missing before the run

In `tools/runpod/` (under review, so not touched):

1. `rp_model.py prepare` accepts only past runs with both of ContraDoc's arms. It must accept a staged folder with the B1 arm alone, at the tag's commit.
2. `pod_model.py` calls a document good only with two arms. It must use the plan's arms.
3. `rp_model.py` counts every launch against the first trial's 5 USD.

Then: the smoke test's reply list for this run; the session folder (`<USER_HOME>\local\shimmer-simulation`, outside the repository) in `config/backup_extra_roots.json`. And the model trial must have passed.

Already checked: the tag's code fits the same machine pin as the trial, and `light_run.py` reads the staged turn.

## 7. Steps

```
S=<USER_HOME>/local/shimmer-simulation/session_1
py -3.12 -X utf8 tools/neg_simulation.py start --scenario docs/loop/stages/drafts/NEG_SIMULATION_SCENARIO_DRAFT_20261210.json --session $S
   each turn:
py -3.12 -X utf8 tools/neg_simulation.py stage --session $S --out <USER_HOME>/local/shimmer-simulation/staged_1
   (the RunPod steps of RUNPOD_MODEL_TRIAL_20261210.md section 7, once section 6 is done; unpack the evidence)
py -3.12 -X utf8 tools/neg_simulation.py take  --session $S --run <evidence>/sim_turn1/B1/b1/simulation
py -3.12 -X utf8 tools/neg_simulation.py page  --session $S
py -3.12 -X utf8 tools/neg_simulation.py move  --session $S --moves H2,L2
   after turn 3:
py -3.12 -X utf8 tools/neg_simulation.py packet --session $S
py -3.12 -X utf8 tools/neg_simulation.py readers --session $S --a first.json --b second.json
   the showing: a new session, turn 1, the same moves, then
py -3.12 -X utf8 tools/neg_simulation.py page  --session $S2 --recorded $S
```

## 8. What the owner decides

1. **The scenario.** The shared hall as drafted, or another? Any sentence can change before the first run. Recommended: as drafted.
2. **The form of the advice.** With written reasons, or as the preview ships, without? Recommended: with reasons. The readers have nothing to judge otherwise; but the quote check then does little (section 5).
3. **The pass line.** Yes to the figures in the pre-registration? The session itself should pass; the advice will probably not, and that is said beforehand.
4. **Money.** Up to 3 USD for four runs and a spare, on the A5000 or RTX 3090, inside the 40 USD and outside the first trial's 5? Recommended: yes.
5. **Who plays.** Will you pick the sentences for both sides yourself? Recommended: yes.

## 9. Uncertain

- No model has run on RunPod; every time here is carried over from Lambda.
- The evidence folder's path in section 7 is read from the code, not seen.
- Whether the bare model answers this short scenario in readable form.
- The person can pick only ready sentences. If Shimmer suggests new wording, it can be read but not played.
