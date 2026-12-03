# Live negotiation session: beta build plan and the 10 January demo (D-1201), draft, revision 2
Revision 2, 2 December 2026 (first draft 22756837), takes in two Opus reviews (both approve with conditions).
Seckin 16:13 (G-20261202-1617): a live session for the AINF 2027 Exhibit Hall demo. 16:14 (G-20261202-1615b): built
IN THE BETA, rented-machine ceiling 800 for this job only. 16:17 (G-20261202-1619, -1620): implementation (code,
machines, money) only after every D-1193 item has ended and he has answered a SORU; design and reviews now, free.
Plan only: nothing launched, spent or built. No item, card, key, prompt or reply was opened. Figures are
**measured** (with record) or **estimate**.

## 1. Scope
- **Audience sees:** one synthetic scenario, about 12 proposals, 2 earlier rounds on the table, then up to 3 live
  rounds. Side X gets Shimmer's advice each round, side Y none. Per round: the proposals, X's advice entries, under
  each its quote (marked in the history text) and whether Python found it, and a round clock.
- **Presenter** presses "next round" on the desk page and talks during the wait. **Players:** a driver plays both
  sides (Claude through the API: the environment, not part of Shimmer); side X's moves can be taken by hand.
- **Where it runs:** advice on one warm rented gpu_1x_a10 (pinned open model, light path); desk page and driver on
  the laptop; a second warm machine stands by on the demo day.
- **Recorded fallback:** the session recorded at a rehearsal, a static request-free folder, labelled "recorded
  showing, no model call, run of <date>" on every screen.
- **Default form, decided from measurement (section 3):** round 1 live and the rest recorded, unless the kept-loaded
  option passes its line; then all rounds live. No outcome claim; no real or held-out item.
- **The demo's cards:** a demo-only NEG-SYNTH-A set (one scenario, one spare) generated fresh by role S from a new
  seed, used for no figure ever, released for display by its own decision id, duplicate-checked (ids and counts
  only) against every set used for a figure. If generation is not approved: two v2dev_1 cards, retired from every
  later v2dev_1 measurement by a DECISIONS line before first use. The seed and the card path are never printed.
- **Who runs it:** role S runs the driver in rehearsals (the lead reads timings and counts only, never a card or
  reply); paid starts are start files placed by the lead; Seckin presents R2, the dress rehearsal and the demo.

## 2. Components and order of building
1. **Driver** (`tools/neg_live_session.py`): session state; per round build X's prompts (neg_advisor.py build,
   groups b1 and system_advice), stage and upload them, call the warm machine, read answers, run neg_quote_gate.py
   and neg_quote_compose.py (unchanged), write a round record, ask the players for moves. NEG_SIM's missing pieces
   all live here or beside it: 1 card picker by counts, 2 counterpart view, 3 stager for one-item chunks (run again
   every round), 4 two-player runner with a declared move format (proposal id plus one declared action), 5 timers.
   Alias from config/agent_registry.json; call and spend cap in the spend store.
2. **Player prompts:** each player gets its own mandate and positions and the table; X also its own advice. Fate
   labels, the other side's mandate and red lines, generator metadata and seed go to no prompt (fixture check).
3. **Appended-round card:** after a played round, Python builds the next card from declared move ids only (no model
   text), checks it with the set's validator, finds it by set name (D-716). On screen: "history of round N: the
   moves played here, written by Python from move ids".
4. **Round view on the desk** (DESK-A): data-free view over new token-gated routes; texts in DESK_TEXT (EN, TR).
   In the hall the server binds loopback only and the token is required (no keyless mode).
5. **Quote display and timing:** quote under each entry, highlighted by the gate's offsets; seconds per round for
   build, stage and upload, machine call, gate, compose, moves, saved in the round record.
6. **Warm start:** `live_start.cmd` (`light_run.py run --purpose live-neg-... --keep-warm --hold-minutes N`, a
   warm-up round on the spare), `live_stop.cmd` (terminate), minutes to the ledger deadline on the desk.
7. **Recorded showing:** a separate static builder (`tools/build_live_session_demo.py`) with its own check;
   build_demo.py reads only multi-round review runs and benchmark/dev_cases and is not bent to this. DEMO-A text
   in CLAUDE.md and CLAUDE_REFERENCE.md names the new folder kind.
8. **Scoped spend row and its code** (section 7), before any paid launch. 9. **Checks:** one fixture check per
   tool, run singly; the desk view walked on a local server with a mock driver.

Order after the SORU: 8, 1 to 4 in parallel with the card generation; 5, 6; L1; go or no-go; speed windows;
rehearsals; 7. Inputs from the D-1193 items: the timing pilot's round time, the #241 phase table, Phase B's result
(whether its tree may be the session's commit, else attempt 4's bound commit).

## 3. Speed: what is slow, the expected time, and the go or no-go
Negotiation item, bare groups: about 201 to 349 s (**measured**, 1 Dec, derived). Shimmer side: 5 to 9 minutes warm
(**estimate**). Per round on top: package, stage, upload, checks, download about 30 to 60 s (upload 10 to 23 s
**measured**). Each reuse call is a new process; proposals and groups run in sequence.

| Option | Effect (estimate) | Against the measured package (rule 9: no switch of engine) |
|---|---|---|
| A. Driver automates build, stage, gate, compose | hand minutes become seconds | same package |
| B. Model kept loaded between rounds: a resident loop of the SAME pinned engine on the light path (new code in light_remote; VLLM-ROUTE-A covers sealed B3 local_auditor agents only and is another engine, not used) | removes the per-call load, share unknown until L1 | same package if outputs are identical on development items, else stated |
| C. Proposals and groups in one wave | several times faster; needs B | may change answers: checked, stated |
| D. Later rounds advise only on changed proposals, rest "carried" | rounds 2, 3 shorter | same package; operator's choice |
| E. Tighter token limits | seconds per entry | another setting: last resort |
| F. Larger machine type | faster | only the hardware changes, written before any read; outside the 50 |

- **Expected with A and D only (estimate): round 1 about 6 to 10 minutes, later rounds about 2.5 to 4** (a third of
  the proposals changed). That misses the proposed lines (round 1 within 4 minutes, later within 3).
- **Go or no-go, in the beta, right after L1, from measured seconds:** if round 1 is within 4 minutes, all rounds
  live. Else one window measures B (then C): if B passes both lines, all live. Else the default form stands: round
  1 live under the presenter's talk, the rest recorded. E and F are tried only on Seckin's word.

## 4. Honesty rules on screen
- First line: which system ran. Side X is "Shimmer (quote-checked), negotiation advice form" only after the
  composing step ran on that round; before it, entries carry their prompt group's name. Never "composition (d)".
- Each entry "written by the model". Its quote: "found in the text by Python"; or "not found: entry taken from the
  bare model", and that entry says whether its own quote was checked or "not checked".
- Every speed option in force is named ("model kept loaded", "one wave", "carried from round N", limits). With C
  or E in force, attempt 4's figures carry "measured on another setting" or are dropped from the screen.
- Round clock label: "warm machine, start-up not included". Recorded showing: recorded times, labelled.
- Side Y "no advice"; players "both sides played by Claude through the API, not part of Shimmer" or "by hand". A
  poor or empty entry is shown and marked; no retry the screen does not show.
- Footer: "synthetic scenario made for this demo; one session; outcome shown, not measured; Shimmer
  (quote-checked) was selected on test sets after their results were seen"; D-1200's note beside any figure.

## 5. Time in the beta (back-to-back, rule 5: nothing waits for the night; all estimates, +0300)
Now, free: reviews done, this revision, one FOR_SECKIN heading. T0 = the last D-1193 item ended and Seckin's SORU
answer in hand. The queue today still holds attempt 4 (prereg DRAFT), the simulation pilot, #312, Phase B, the
adapter reads, ContraDoc, causal, #241, the gates and clean install: **T0 between 3 Dec 10:00 and 3 Dec 22:00**
(estimate; the lead gives it again from PLANNED_STEPS in the SORU).

| Step after T0 | Paid | Done by |
|---|---|---|
| Guard and light_run code with fixtures (section 7); card generation by role S; driver, prompts, appended card, desk view, quote display, timing, checks (parallel helpers) | generation only | T0 + 8 to 12 h |
| Warm start wiring, start files, role_start_check PASS; budget line of section 7 | no | T0 + 10 to 14 h |
| L1: first live rounds (hold 120); go or no-go | yes | T0 + 12 to 16 h |
| L2 to L5: B, C, D, and E only if asked (hold 90 each) | yes | T0 + 21 to 25 h |
| R1 full rehearsal (hold 120); fixes; R2 with recording (hold 150); recorded showing built | yes | T0 + 32 to 38 h |
| Seckin's own try; reference text; rented gate and clean install again on the new tree | gate, under 750 | T0 + 38 to 46 h |

**The beta's end under this order: T0 plus 38 to 46 hours, 5 December 00:00 at the earliest, about 5 December
20:00 with the late T0 and the buffer.** It moves hour for hour with T0 and the SORU answer.

## 6. Cost
**Rented machines, at worst caps** (cap = minutes x 1.29 an hour x 1.3 x 1.5; expected about half, as machine N:
cap 3.35, expected 1.8): L1 5.03; L2 to L5 15.09; R1 5.03; R2 6.29; one spare window 5.03. **Beta sum at caps 36.47
of the 50; expected 18 to 22 (estimate).** Card generation for two cards: not priced here (role S states it from
the generator's last record; an OLMo pass counts in the 50, an API generation under the API cap).
**The end re-gate** (cap about 3, guard forecast 2.93) is general work: it runs only if the reaper's reading at T0
leaves that room under 750; the SORU states the room, and if it is short Seckin is asked.
**API, separately** (ceiling 160; store about 88.4, about 118 to 120 with planned caps): this job's cap 20.0 in the
beta (about 3 USD a played session is one forecast, no measurement), stop at the cap: about 140 of 160.
**January, asked in the same SORU:** dress rehearsal on two machines 12.58, check round 3.77, demo day two machines
15.09: 31.44 at caps, plus API about 15. With the beta at caps that is 67.91 of machines, so January needs either
the beta's actual under 18.5 or Seckin's word for about 20 more, and the API ceiling raised to about 175.

## 7. Keeping 750 and 800 apart (guard, reaper, ledger)
- **Today:** one ceiling in config/loop_spend_limits.json (197 plus 553 = 750); `read_spend_limits` ignores other
  keys; `check()` takes no purpose; light_run.guard_decision passes none. The budget ledger (2 Dec 09:38) says
  budget 751, hard stop 750: the reaper ends every loop machine at it and the guard's caps are limited by it.
- **Row:** `"scoped": [{"purpose_prefix": "live-neg", "extra_usd": 50, "decision": "<id>", "note": "..."}]`.
- **Guard code:** reader validates the row; spend, running caps and overrun reserve summed by purpose prefix.
  Admission and cap for a `live-neg` launch: ceiling = min(800 minus total committed, 50 minus scoped committed).
  For any other launch: 750 minus general committed (total less the scoped sum). Storage counts as general.
- **light_run.py:** guard_decision and launch pass the purpose; a reuse call is refused unless its purpose prefix
  equals the machine's (a reused machine keeps its purpose); the prefix `live-neg` is reserved: run-set and the
  sealed controller refuse it, so no other work can carry it.
- **Fixtures:** admission and cap on both sides; a non-live-neg launch cannot draw the 50; live-neg cannot pass 50
  or 800; a reused machine keeps its purpose; live-neg overrun counts on the scoped side.
- **Budget line:** a `budget_change` line (budget 801, hard stop 800, new warning) is written only after the guard
  code is in. From then the reaper's backstop is 800 for all work; 750 for the rest is held by guard admission and
  caps alone. That is said in the SORU.
- **Re-seal:** loop_budget_guard.py and instance_reaper.py are CONTROL_FILES (prepare_ordinary_final_run.py:215).
  Before the guard commit the lead records in DECISIONS, for every sealed bundle (CD_FRESH_60, attempt 4's seal,
  any other), the ledger proof that it has run; one not run is run first or re-sealed. The T0 order gives this.

## 8. What runs on the laptop, and what leaves it
Laptop, nothing heavy: the driver, gate and compose on small files, the local desk server, the static build,
single fixture checks. No model, pipeline or full gate; disk checked before each build step.

| Goes to | What | Never |
|---|---|---|
| Claude API (provider) | players' prompts: the demo card's proposals, own mandate, X's advice | labels, seed, other side's mandate, any other set |
| Rented machine | code archive of the commit, the round's staged prompts, pin, install lock; results come back | keys, .env, other sets |
| USB stick and the screen | the static recorded folder (round records of the demo set) | tokens, ssh key, ledgers, private records |

## 9. Risks and the fallback
| Risk | What is done |
|---|---|
| A round is slower than the line | go or no-go after L1; default form; the clock is shown as it is |
| Hall network fails | phone connection, tested at the dress rehearsal; else the recorded showing |
| Machine does not start or ends (capacity; the 60 s ssh start timeout of 1 Dec) | spare machine; start 45 minutes early |
| API refused or at its cap | side X by hand, side Y from recorded moves, labelled |
| A D-1193 item or the SORU answer is late | the end moves with T0; the recorded showing from R1 can close the beta |
| Fallback order on the day | main machine; spare; round 1 live and the rest recorded; the recorded showing alone |

## 10. After the beta: calendar to 10 January (paid steps on the January answer of the SORU)
| Dates | Milestone |
|---|---|
| 6 to 28 Dec | Remaining speed work, talk track; 28 Dec: form of the session fixed |
| 4 Jan | Code freeze for the session path |
| 6 Jan | **Dress rehearsal:** the full hour, demo laptop, phone connection, spare machine, one forced failure; its record becomes the final recorded showing |
| 7 to 9 Jan | Fixes for found faults only; fallback folder on the laptop and a USB stick; 9 Jan nothing changes |
| 10 Jan | Machines started 45 minutes before; warm-up round; the session; `live_stop.cmd`; the deadline ends them |

## 11. The SORU at T0 (one heading) and what is not verified
SORU: start (yes or no); the round lines; option D; the demo-only set and its generation cost; the budget line
(801, 800) and what it means; the room for the end re-gate; the January money (machines and API ceiling).
Not verified: the Shimmer side's round time; weights loading on each reuse call; that a resident loop of the pinned
engine gives identical outputs; API cost per session; whether light_run.py is a bound file; the hall's network.
