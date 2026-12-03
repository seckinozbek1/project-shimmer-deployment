# Two-sided negotiation simulation: pilot design (D-1173, sized by D-1193), 2 December 2026, revision 2

Design only, nothing launched or spent; revision 2 takes in two Opus reviews. Read: D-1173, D-1175, D-1192, D-1193,
PLAN_750_20261202.md, the attempt 4 prereg, light_run.py, neg_advisor.py's flags and lines 958 to 968, structure
keys of config/neg_synth_v2.json, rules 11, 20, 22. No item, card, answer key, prompt or reply was opened.

## 1. The question and what this pilot answers

Two halves: (a) is Shimmer fast enough, with 10 to 15 proposals and 2 to 3 rounds of history, to be useful inside
a round; (b) does the supported side end up better off. The pilot gives one reading for (a) and shows (b) as a
transcript only. It measures advice turnaround (request to advice in hand), not team time saved. It has no outcome
measure by design (D-1193); that is not a "not read" under rule 20: every advice entry of both sides is counted.

## 2. Set-up

- Scenario: one card of the development set v2dev_1, picked by role S by seed and by structure counts alone
  (exactly 12 proposals in the current round, at least 2 earlier rounds). The lead never opens it.
- History is the card's own earlier-round positions, rendered into the prompt. No `--earlier` file: the build
  reads it only for a retrieval group (neg_advisor.py:966), and no retrieval arm (QSR) runs here. Role S states in
  its hand-back, as a count, that the built prompts show the earlier rounds. Nothing is played on the machine.
- Side X (the card's advised party), Shimmer: prompt groups b1 and system_advice with the derived audit under the
  shipped config. Its replies become "Shimmer (quote-checked)" only after benchmark/baselines/neg_quote_compose.py
  has run (attempt 4's QS form, rule 22); before that they are named by their group.
- Side Y (the counterpart), bare model: group b1 alone on a view of the same card with Y as the advised party (same
  model, decoding, token limits and "not sure" option).
- Counts, both sides (rule 20): entries delivered of 12, not sure, format failures, late. Late or missing counts
  as not delivered. Kept and taken-from-b1 counts stand beside the Shimmer side.
- Walk-through, API only, after N has ended, run and kept by role S: the current round is played once. Claude plays
  both negotiators (the environment, not part of Shimmer, rule 1); each sees its own mandate and its own side's
  advice, never the other's advice or the fate labels. One transcript, "direction not claimed"; the result goes to
  FOR_SECKIN under one heading and the lead does not open the transcript.
- Fallback, declared before launch, if the Y view cannot be built (section 7, piece 2): both advice sets are for X
  and the round is walked twice against the same Claude counterpart, labelled "two worlds, not head to head". The
  bare advice for X is then the first call's own b1 group; the second call adds only the bare-alone timing.

## 3. What is measured

Columns are taken from the prompts' group, never from light_run's arm field (it says B1 for every negotiation
replay). Sources: light_run_summary.json `timing`, the remote stage rows, the replay measurement, role S's timers.

| Row | Shimmer side (X) | Pipeline alone (X) | Bare side (Y) |
|---|---|---|---|
| Role S prompt build | s | in the same build | s |
| Machine call, warm (package, upload, remote, download) | s (b1 + system_advice + audit) | s (system_advice + audit) | s (b1) |
| Role S quote gate, then compose | s, s | gate only | none |
| **Warm line** = the three rows above | s | s | s |
| Warm line plus start-up | s | s | s |
| Delivered of 12, not sure, format failures, late | counts | counts | counts |

- The Shimmer side's time includes its own b1 group: the system needs it. Pipeline alone (rule 11) is filled only
  if the replay measurement holds seconds per prompt; if it does not, the column is replaced by the line "the call
  cannot be split by group; the Shimmer time includes its b1 group".
- Start-up is borrowed from item 8's first launch of N (launch request, activation, ssh ready), both calls here
  being reuse calls; printed as "borrowed, one reading" beside the 33 cold launches of 1 Dec (430 to 1,030 s).
- Call order: X first, then Y. Printed under the table: "order not balanced, one reading". Each reuse call is a new
  process; whether weights load again was not verified, and the stage rows will show which case was measured.
- "Fast enough" needs a round length; none is declared anywhere I read, so the judgement is the operator's.
  Forecast (attempt 3: 200 to 349 s an item): Shimmer side 5 to 9 minutes, bare 2 to 4, warm; start-up about 10.

## 4. Why there is no outcome table, and what one would need

One scenario, one walk-through: any difference is one coin toss, and the sides do not start equal (different
mandates, red lines). So: transcript only. A real outcome measure would need, written before any run:
- Gain computed in Python from declared positions (POSITION-GAPS-A), never read from words: per side, red lines
  held and the share of its declared positions the end state moved toward; headline: supported minus unsupported.
- Sides swapped on every scenario, blind scoring (no arm name on any end state), fixed declared players, the same
  retry rule for both sides.
- The unit is the scenario: the average over its swapped walks and their repeats. Rough normal approximation at 80
  percent power: about 32 scenarios for a medium effect (0.5 standard deviations), about 88 for 0.3. The real
  figure comes from tools/negotiation_power.py on a pilot variance that does not exist yet. A reading per party
  structure multiplies the size by the number of structures; otherwise the read is overall only.
- Walks = scenarios x 2 (swap) x repeats. At 2 repeats: 128 to 352 walks; at about 3 USD a walk, 380 to 1,050 USD
  of API. Machine: four advice sets a scenario (Shimmer and bare for each party) from two calls, since the Shimmer
  call also yields that party's b1: about 10 to 27 USD warm, 15 to 40 with start-up. This replaces revision 1's
  "20 to 55", which counted per walk. It does not fit the beta, on the API side above all.
- Synthetic cards are validation level only (NEG-SYNTH-A). A confirmatory read needs real items not used in
  development (rule 11's line).

## 5. Cost

Lambda (0.0215 USD a minute): inside machine N (item 8's launch, hold 80, shared). N's cap 3.35, controller bound
3.14, expected 1.8 for items 8 and 9 together; this item adds nothing to those figures, because a reuse call does
not pass the guard and N ends at its deadline at the latest. Own share expected 15 to 25 minutes, 0.3 to 0.55.
Whether both calls fit before N's deadline is not known ahead (section 6 decides at each call). If N is not
available: its own machine at hold 40 (cap 1.68, hard bound 1.46, expected 0.8).

API, separately (own 160 ceiling, D-1130): cap 5.0, at most 60 calls, stop at the cap; expected 2.5 to 3.5 (attempt
3: 2.02 for 36 calls). Store about 88.4; with the planned caps (causal cloud 19.96, attempt 4 3.5, ContraDoc 1.5 to
3.0) and this 5.0: about 118 to 120 of 160. Checked again from the spend store right before the walk-through; if it
does not fit then, the walk-through is skipped and the timing table stands alone.

## 6. Run lines (TO_FILL from attempt 4's FINAL prereg and role S's hand-back)

N is launched by item 8's own line with `--keep-warm`. Before each call the lead writes to DECISIONS.md the minutes
N has left to its ledger deadline. X needs at least 30 (run 20 plus light_run's reserve 10), Y at least 22.

```
py -3.12 -X utf8 tools/loop/light_run.py run --commit <attempt 4 bound commit> --pin <pin as attempt 4> ^
  --install-lock <install.lock as attempt 4> --staged <SIM staged dir> --items sim_x_qs ^
  --arms B1 --component "negotiation simulation pilot, side X: groups b1 and system_advice (D-1193)" ^
  --b1-passes <passes_sim.json> --reuse <N> --keep-warm --run-minutes 20 --item-minutes 12

py -3.12 -X utf8 tools/loop/light_run.py run --commit <same> --pin <same> --install-lock <same> ^
  --staged <SIM staged dir> --items sim_y_b1 ^
  --arms B1 --component "negotiation simulation pilot, side Y: group b1 (D-1193)" ^
  --b1-passes <passes_sim.json> --reuse <N> --run-minutes 12 --item-minutes 8
```

- After X ends or stops, for any reason: Y starts at once if N has 22 minutes left; otherwise, or if Y is refused,
  `py -3.12 -X utf8 tools/loop/light_run.py terminate --name <N>` at once. N never waits warm.
- If Y did not run, the result is labelled give-way step 4 of the plan (Shimmer timing only, no bare side, no
  walk-through). Y has no `--keep-warm`, so a Y that runs ends N. passes_sim.json has attempt 4's form.
- After a transport stop: `light_run.py fetch --name <N> --out <run folder> --wait-minutes 15`.
- Role S, Python only, each step timed: `neg_advisor.py build --set <one-card set> --form advice --groups
  b1,system_advice --out ...` for X and `--groups b1` for the Y view; after the runs `neg_advisor.py answers`, the
  quote gate, the composing step, the table. The walk-through has no run line (piece 4).

## 7. Tooling: what exists and what is missing

Reused unchanged: light_run.py (reuse, keep-warm, component mode, timing record), neg_advisor.py (build, answers),
neg_quote_gate.py, neg_quote_compose.py, tools/loop/cloud_reference_spend.py, tools/negotiation_power.py.

Missing, stated plainly:
1. **Card picker by structure counts** (seed, proposals, earlier rounds): no such command was found. A small role
   S script, counts and ids only. If no card has exactly 12, the nearest count from 10 to 15, written on every line.
2. **The counterpart's view.** An item has one advised party (`persona`) and the build has no flag to advise
   another. A role S script, with a check that Y's mandate and positions are declared well enough to render. The
   fallback still needs a smaller piece: a mandate file for the Claude counterpart from Y's declared positions.
3. **A stager for two one-item chunks** (sim_x_qs, sim_y_b1), by nat4_stage.py's method, hashes only. Not written.
4. **The API walk-through runner. It does not exist.** Needed: two players from declared prompts; the model alias
   read from config/agent_registry.json; no retries; a hard call and spend cap written to the spend store; fate
   labels kept out of every prompt; and a declared move format: each move names a proposal id and one declared
   action (accept, reject, or a declared wording id), the round ends when all 12 proposals carry a final move from
   both sides or at the turn limit, and the end positions are written as declared ids, not prose. A new tool with
   fixture checks. Without it the pilot is the timing table alone.
5. **Timers and a timing reader**: role S's build, gate and compose seconds, and a reader that joins them with the
   two light_run_summary.json files, the stage rows and item 8's start-up into section 3's table. Not written.
6. **An outcome scorer.** Does not exist and is not built for this pilot (section 4). light_run has no mode that
   alternates machine and API, and none is proposed: a machine would wait warm and idle while the API plays.

## 8. Labels and what was not verified

Every result line: "Pilot, one synthetic development scenario; advice turnaround, one reading, order not balanced;
outcome shown, not measured; Shimmer (quote-checked), selected on test sets after their results were seen; kept
and taken counts beside." A part left out (piece 2 or 4 not built, Y not run) is named on the same line.

Not verified: that v2dev_1 holds a card with exactly 12 proposals and 2 earlier rounds; that the built prompts
show the earlier rounds (role S states it); that the replay measurement holds seconds per prompt; the seconds for
a 12-proposal item and the API cost per walk (forecast from attempts 3 and 4).
