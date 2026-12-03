# v2val_1 set rule (D-1109), dated record before any draw

Status: DRAFT for commit (lead helper, 30 Nov 2026). To be committed on the lead branch BEFORE role S's A1 select
draws v2val_1 (the draw is the first act that makes a v2val_1 card). Decisions: D-1092 (strata, target, draw, offset),
D-1108 (draw and generate now; one-look rule), D-1109 (this rule, what the lead reads, caps), D-1081 (standing
approval and step sizes), D-708 (5 USD Lambda step limit; not used here). It holds rules only: no v2val_1 figure, no
key, no label, no card content. Nothing in it changes after a v2val_1 card exists; a change needs a new dated decision.

## 1. The set

- Set v2val_1 of config/neg_synth_v2.json at the bound commit f16924b83744d853473b22c225593ab704f3d585 (the D-1092
  strata key, one key on the v2val_1 entry): purpose validation, target 40, drawn 80, seed offset 41000.
- Strata (D-1092): two_singles 10, teams 10, one_vs_coalition 10, three_or_more 10. A card's structure is its seed's
  stratum (tools/neg_synth.py stratum_of: (seed // 2) modulo 4 in the scorer's order two_singles, teams,
  one_vs_coalition, three_or_more), fixed by the seed before generation, never read from generated text.
- Draw: once, by GEN_API11 step a1's select (launch.py select, draw_set_folder), with the bound draw command and role
  S's one seed base, into role S's card folder work\keys\v2val_1. No other draw of v2val_1 is made. A refused seed
  leaves the folder short; it is never replaced.
- No card is shared with v2dev_1 or v2pilot_1 (item id, seed or file); select refuses otherwise.

## 2. The set rule (D-1109 item 1)

1. Per party structure, the first 10 ASSEMBLED items in recorded seed order form that structure's part of the 40.
2. Assembled means: the Python validator and the deduplication passed, the assemble step exited 0, and the card was
   not abandoned.
3. No borrowing between structures. A structure over 10 assembled has overflow items: counted, never labelled, never
   used.
4. Abandoned (provider-refused), unassembled or never-started cards are unused draws: counted and listed by position,
   never swapped in out of seed order.
5. A shortfall (a structure under 10 after the last card) is reported per structure, never filled from another
   structure, another set or a new draw. A structure under 5 items is not read for the per-structure bar (D-715);
   nothing is lowered.
6. The labeller clause of config/neg_synth_v2.json split.rule is NOT applied to v2val_1: the labeller's result never
   changes the 40. split.rule is not edited.
7. The kept 40 is computed by `lead_steps.py kept FILE` (FILE = {"assembled": {structure: [set positions]}}):
   positions and counts only.
8. Regeneration only under NEG_SCALE section 8 on the kept set, by a new dated decision (a fresh draw of the whole set,
   its seed and reason recorded before any arm is read).
9. This rule is copied into the first generation FINAL pre-registration (a1) before any reply exists.

## 3. Wave shapes (positions in recorded seed order; GEN_API11 STEP_ORDER a1, b1, a2, b2, ...)

| Wave | Step | Positions | count | spares | abandon_stop | exhausted_stop | cap_usd | deadline_seconds |
|------|------|-----------|-------|--------|--------------|----------------|---------|------------------|
| 1 | a1 | 1 to 22 | 18 | 4 | 5 | 6 | 4.99 | 21315 |
| 1 | b1 | 23 to 44 | 18 | 4 | 5 | 6 | 4.99 | 21315 |
| 2 | a2 | 45 to 52 | 6 | 2 | 3 | 4 | 2.00 | 7145 |
| 2 | b2 | 53 to 60 | 6 | 2 | 3 | 4 | 2.00 | 7145 |
| 3 | a3 | 61 to 68 | 6 | 2 | 3 | 4 | 2.00 | 7145 |
| 3 | b3 | 69 to 76 | 6 | 2 | 3 | 4 | 2.00 | 7145 |
| 4 | a4 | 77 to 80 | 3 | 1 | 2 | 3 | 2.00 | 3603 |

- A later wave starts only on the per-structure assembled counts of the waves before it (some structure under 10
  kept), with whole contiguous ranges; no wave is aimed at a structure, so no choice depends on an item's content.
- If the drawn folder holds fewer than 80 cards, every later range moves up as a block; the ranges are fixed at the a1
  FINAL from a1's select (folder card count) and not changed afterwards.
- earlier_cards_sha256 of a step after a1 is launch.earlier_chain_digest of inputs\earlier_steps.json (each earlier
  step's select output); fill_check.py --earlier-steps checks it.

## 4. Caps (D-1109 item 3, D-1081)

- A generation step of 18 items: at most 4.99 USD. A step of 1 to 6 items: at most 2.00 USD. Any other count is
  refused (launch.step_values_problems, fill_check.py). Each cap is the step's (e) figure and its heading figure.
- Generation falls under the D-1081 standing approval with the lead's heading per step (one heading, one run) and
  does not wait. Validation labelling does NOT fall under D-1081 and waits for the operator's answer to one SORU.
- Before each start the lead reads the spend store; no step starts whose cap would take spent plus every open cap
  above the 80 USD Claude API total (a SORU instead).

## 5. What the lead reads before the development bar (D-1108, D-1109 item 2)

- Readable: generation status only: cost, calls, sends, refusals, abandoned and assembled counts per structure,
  selected, finished and not-started counts per structure; per-structure drawn card counts and positions (design
  strata from seeds, not a key); digests, exit codes and fixed names.
- Route measures (a) to (d): pass or fail per pre-registered target only, never as figures.
- Sealed on role S's side (S\sealed_v2val_1\<step>, never read by the lead): the conditional-slot count, any class
  mix, the full measure figures, assemble problem lines, rule-ceiling outputs, label agreement figures.
- The lead-side label hand-back holds counts only. No undecidable-share flag is read before the kept-40 check.
- No system (Shimmer, B1, the cloud arm) runs on a v2val_1 item and the lead reads no v2val_1 key or label until the
  development bar is written and committed.
