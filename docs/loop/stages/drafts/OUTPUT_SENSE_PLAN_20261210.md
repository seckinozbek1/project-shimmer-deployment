# Making Shimmer's advice sensible: plan (10 December 2026)

Free preparation (D-1443), revised after two reviews; nothing run or spent. (P): a proposal. Costs and chances are estimates.

## 1. What is wrong

Blind readers, the same 26 invented negotiations, about 5 proposals each (3 December, two readings where shown):

| Answers | Wrote reasons? | Logical, of 26 | Soundly reasoned, of 26 |
|---|---|---|---|
| Shimmer before C1 | no | 13, 9 | 6, 6 |
| Shimmer as in the preview (C1) | yes | **5**, 4 | **4**, 3 |
| Two prompt rewrites (C2, C3) | yes | 3, 4 | 2, 4 |
| Bare 7B model | no | 9, 6 | 4, 4 |
| Large cloud model | no | 23, 22 | 12, 12 |

The rows are not fully comparable: only C1 to C3 gave a reader reasons to fault. Read side by side on 10 December, C3 and C1 beat the version without reasons on coherence (0.65 and 0.62 against 0.27) and slightly on reasons (0.48 each against 0.43). So written reasons did not clearly make things worse. Both readings put the cloud far ahead.

**Real examples** (November pilots; rule 29 keeps the 26 items' texts for the owner):

- *Bad.* Pandemic treaty, advising the EU: "accept" on all 19 proposals, including both "shall" and "should" for the same sentence.
- *Bad.* "Effect : 's wet: wet wet its wet round wet that limit". Three of 17 short texts collapsed like this.
- *Good.* "The Joint Smoke Forecasting Centre would receive alerts and assess the situation before deciding the appropriate action."

## 2. Possible causes

| Cause | Evidence | How sure |
|---|---|---|
| **A. The wrong training.** Shimmer's 7B writes advice with an add-on (checkpoint 168) trained only to extract from documents | It built rejections on other sides' views 28 times in 143; the bare model, without it, 7 in 108. But going against its own side was equal (35 in 143; 26 in 108), and the bare model read no better | **Untested.** The bare model also ran without Shimmer's checks |
| **B. A 7B model is too small** | Cloud: 4 in 122 against its own side | Likely, unproven until A is tested |
| **C. Too much in one answer** | A pilot accepted 170 of 179 and rejected the other 9: no counter-offer at all | Possible. The old step-by-step method never rejected, but that was traced to its question, not to the model: 73 of 85 of the side's positions were older than the proposal they were compared with, so "does the position oppose it?" had no answer (NEG_CONFLICT_FIX_REPORT.md) |
| **D. The prompt** | The studies blame C1's forced "give" and missing rules for choosing a stance; C2's restated positions, "middle ground" counters that moved away, and objections borrowed from a neighbouring proposal. C3 fixed C2's; logic did not rise | A part, probably not the main one |
| **E. Python's steps** | 24 of 120 proposals deleted; "accept" can return on a red line; quotes filled in before being checked | Certain; effect on sense unknown |
| **F. The measure** | One bad line fails an item; the same answers fell from 16 to 5 on strategy | Certain; does not explain the cloud's lead |

The 35 of 143 is from before the position blocks. After them Python counted 0 stances against the side's own latest position, so today's faults are others, and uncounted.

**Not to repeat alone:** prompt wording, a strategy line, reason first, position blocks.

## 3. What to do

**Step 1. A small screen. About 1 USD, cap 3; 1 to 2 machine hours, four reading sessions.** Ten of the 26 development items, about 50 proposals, three writers with the same question:

1. the 7B as today, with the add-on;
2. the same 7B without it;
3. a 14B (Phi-4, already Shimmer's judge; no record of it advising).

One proposal at a time: both sides' positions, the red line, one invented worked example, a two-sentence reason, then the stance. The question is the "compare" form built as that fix: does the proposal give what the side's position asks for? First count how many positions predate their proposal in the ten items. Nothing about the proposal is cut away. All answers go in one shuffled pile, with C3's and the cloud's saved ones.

*The checker:* today it is Phi-3.5, the same family as Phi-4, and no family should judge itself. So it is **off for all three**. If Phi-4 wins, the plain Qwen 7B checks it. A new writer needs the owner's approval.

*Chances:* removing the add-on helps, 1 in 4; the 14B, 2 in 5. *Stops if* no writer gets at least 6 in 10 proposals right and 10 more than today's 7B. Needs the RunPod trial passed and a day or two of launcher work; the prompts are built by role S, which holds the items.

**Step 2. Repair cause E. Free.** Partly done: keeping deleted proposals, marked, is built and replayed (4 December, branch fix/nd36-restore); the automatic scores rose by 0.13 to 0.20. Reuse it. Left: withdraw red-line accepts last; check the model's own quote first.

**Step 3. The positions page. Free, a day or two.** For each proposal: your recorded position, your red line, and what the others said, in their own words. Built whatever happens: it is the frame any advice sits in, and the quickest sensible thing to show.

**Step 4. The test. About 1 USD, cap 3.** The winner and the preview, once, on 20 items nobody tuned on.

**Line-by-line reading: dropped.** The screen's readers say why each bad line is bad.

## 4. How it is measured

Locked before each run. Two blind Opus readers judge every proposal, side by side:

- **Meaning:** would a person know what to do and why, with no contradiction?
- **Linked reason** (only where one was written): is it about this proposal and side, true in the record, and does it support the advice?

A split counts as no. Repeated lines and the cloud's answers are hidden in the pile. If repeats differ in over 1 of 10, one reread; a second time, it fails.

**Pass at step 4 (P):** over *every* proposal, at least 8 in 10 are right on both, or say "unsure" with a sound reason; "unsure" at most 2 in 10; more right than the preview; no red-line accept.

## 5. What to expect

More wording will not rescue the 7B. The 14B may land halfway to the cloud; passing step 4 is about 1 in 6. If it fails, the positions page stands alone and says: "Shimmer shows what each side has said; it does not tell you what to do."

**Issues:** #373 waits. #344 needs step 2. #352 covers "unsure". #332 and #259 come after step 2. To open: linked reasons, the red-line fault, the quote fault.

## 6. Your choices

1. **The screen, up to 3 USD, with Phi-4 allowed to write in it?** It is inside the 40, apart from the trial's 7. *Recommended: yes.*
2. **If the screen finds a winner: unlock the 20 items locked on 3 December (D-1359), and up to 3 USD for the test?** Your own rule (D-1334) then replaces them with 20 new ones in 1.0: perhaps 10 to 20 USD of Claude API credit. *Recommended: yes, only then.*
3. **If it fails, may the beta show the positions page without advice, 0 USD?** *Recommended: yes.*
