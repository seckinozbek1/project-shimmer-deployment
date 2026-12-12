# Negotiation simulation: pre-registration, DRAFT (10 December 2026)

Issue #373. Written before any run; no reply exists. **Every figure marked (P) is a proposal for the owner's yes.** It binds once he says yes and the lead records this file's SHA-256, with the scenario's, the tool's and turn 1's questions', in `docs/loop/DECISIONS.md`. An edit after that ends the registration.

Label on every result: *development; one invented scenario, played once; the outcome is shown, not measured; Shimmer (quote-checked) was selected on test sets after their results were seen.*

## 1. The question

Can a person play a three-turn negotiation with the preview's advice, start to finish, and is that advice worth reading? Not asked: whether Shimmer helps its side do better. One session cannot show that.

## 2. What runs

| Item | Fixed as |
|---|---|
| Shimmer | Version 0.9.0, tag `v0.9-preview`, commit a53cd941, quote-checked: the tuned Qwen 2.5 7B advises, Phi 3.5 mini checks, Python composes with the bare model |
| Beside it | The bare Qwen 2.5 7B, same scenario, run together. The preview alone (before composing) is kept in the files |
| Setting | `neg_advisor_prompt_att3base_coherent.json` as in the tag: written reasons, strategy line, position checks on (owner's decision 2) |
| Addition to the preview | An "accept" on the advised side's red line is withdrawn after composing too |
| Scenario | `NEG_SIMULATION_SCENARIO_DRAFT_20261210.json`: 4 proposals, 3 turns, so 12 answers per arm |
| Machine | RunPod, one card type for the three turns. No arm is compared with a Lambda run (D-389) |
| Retries | The preview's own, for Shimmer only, counted and shown. A failed machine run is repeated once, same questions. A turn whose replies all came back is never repeated |

## 3. Measures and pass lines

**Line A: the session works.** All five must hold (P):

| | Measure | Pass (P) |
|---|---|---|
| A1 | Turns played to the end | 3 of 3 |
| A2 | Every reply saved whole (`take` refuses otherwise) | yes |
| A3 | Shimmer's answers given ("not sure" counts as given, a withdrawn "accept" does not) | at least 11 of 12 |
| A4 | "Accept" shown on a red line | 0 |
| A5 | From asking to advice on the page | at most 60 minutes, every turn |

**Line B: the advice is worth reading.** In at least 2 of the 3 turns (P), both readers say yes to every criterion:

- (a) a person can understand it;
- (b) it is logical and does not contradict itself;
- (c) it is real negotiating advice, not a summary;
- (d) each reason belongs to its own proposal, side and passage;
- (e) the reasons are sound.

**Expected, said now:** A passes; B fails. On 3 December the same setting, on 26 other items, was found logical on 5 and soundly reasoned on 4.

**Reported:** line A and line B apart, never as one. If A fails, the session is not shown and the cause is fixed first. If B fails, it may be shown, with that result on it. The lines do not move after the run.

## 4. How it is read

- Two independent Opus readers at high effort (RULES rule 30), each with no part in building this. Each gets `readers.json` and nothing else: six texts in shuffled order, no model named, and the five criteria. The key stays with the lead. Neither sees the other's answers.
- Every answer is "yes", "no" or "cannot tell", with one sentence why. "Cannot tell" is an abstention and is kept as one.
- Both yes is yes, both no is no. Anything else is open: it goes to the owner as one short list (rule 21), and does not count as yes unless he says so. How often the two agreed is reported.
- **Limit:** only Shimmer's texts carry reasons and a strategy, so a reader can guess which are whose. Line B is therefore on Shimmer's texts alone, and the bare model's readings are side figures. The readers and the builder are of one model family.
- If more than half of an arm's answers in a turn are missing, the reading may be at fault: the raw replies are looked at first, and both the fault and the figure are reported (rule 20).

There is no answer key here, so the negotiation scorers and their guard (NEG-READING-A) are not used.

## 5. Reported beside, exploratory

No pass line, no claim:

- the models' seconds per turn, for Shimmer and the bare model; the cost;
- quotes the model itself wrote that are in the text; answers taken from the bare model; "accepts" withdrawn on a red line;
- answers given, "not sure" and missing, per arm;
- the readers' answers on the bare model's texts;
- which advice the person followed, and where the sides ended;
- the person's own word on whether it helped.

## 6. Not allowed

Changing the scenario, setting, criteria or lines after turn 1's reply is seen; repeating a turn because the advice is poor; showing a recorded turn as live; any sentence that Shimmer "won" or "improved" the outcome.
