<!--
DRAFT ONLY (10 December 2026; D-1400, D-1410, D-1403, D-1342, D-1343; checker findings applied). Not published.
Replaces docs/release/drafts/MEDIUM_ARTICLE_DRAFT_20261203.md. Sources for every figure and citation: SOURCES.md.
Two open points for Seckin before publication: (1) the related-work paragraph is written from the verified list in
MEDIUM_LITERATURE_20261203.md; D-1343 says it goes in on his word; (2) the Cho et al. quote is taken from the
paper's abstract (arXiv v3); its place in the body is not yet located. This comment block is removed before use.
-->

# Checking a model's advice at the moment of use: early results from an open system

*Shimmer is an open-source system that reviews documents and advises on negotiation drafts, with its checks outside
the model. Here is what it shows so far, and what it does not show yet.*

## The problem

Training can place values in a language model, but how well they hold depends on the setting. Cho et al. (2026) find
that constitutional midtraining makes alignment gains more durable, but that "this durability did not extend to
settings that required active resistance to in-context pressure or conflict, where the advantage attenuates after
SFT" (supervised fine-tuning). They do not claim that trained values give way in general.

Advice on a negotiation draft is one such setting. The pressure comes from the other party's text, and advice that
drifts from the party's own position or red lines can do real harm.

## The idea

Shimmer tests a complement to training: checks outside the model, at the moment it is used. As shipped:

- Python decides every check that arithmetic or a field can decide. A model is asked only where Python cannot.
- Anything a model wrote unchecked stays visible and marked, and never becomes a proposed amendment.
- A written constitution governs the agents; only the operator can amend it.

The current Shimmer adds a quote check: Python confirms that each finding's quotes appear word for word, and where
none passes, the bare open model's answer is used. For now this is applied after the review and the bare model have
both run; a single review run is the review part only. Further advisor features, such as red lines as a hard rule,
are built but off as shipped and measured only in development.

Whether such checks hold a model to its party's position under pressure is a hypothesis. Nothing below measures
pressure directly yet.

## The evidence so far

The negotiation benchmark scores conflicts with the party's position (M1), whether the advice matches the next round
(M4) and whether a point is still open (M10). M4 and M10 measure prediction, not advice quality. The clearest result
is on 40 synthetic items not used before (3 December 2026, quote-checked Shimmer before the advisor fix):

| Score | Bare open model | Shimmer | Cloud model (Claude) |
|---|---|---|---|
| Conflict (M1) | 0.480 | 0.643 | 0.923 |
| Advice matches the next round (M4) | 0.404 | 0.462 | 0.532 |
| Open point (M10) | 0.332 | 0.322 | 0.518 |

Shimmer is above the bare model on M4 (+0.058, 95 percent range 0.007 to 0.124) and level on M10. Most of its M1 gain
comes from a scoring step applied to its answers only; scored alike, the gain is +0.017, within noise. On 13 to 16
percent of rows Shimmer's answer is the bare model's. The pre-registered reading is "indicator only". Claude models
wrote and labelled the items, which may inflate the cloud model's lead.

On 14 new contradiction documents (ContraDoc, quote-checked Shimmer with the ContraDoc fixes of 3 December), Shimmer and the bare model each got 6 right
and the cloud model 8. No difference was shown, and always giving the most common answer would score 13.

Development work has not closed the gap. Three versions aiming for one coherent piece of advice per item missed their
pass lines on 26 development items. The latest are 10 to 23 points behind the cloud model; the target is no more than
10, and only one of their scores meets it. In a paired blind reading (10 December) the cloud model's answers were preferred most often on every criterion.
That reading ranks answers only against each other, cannot turn a missed pass line into a pass, and its readers are
Claude models, so they may favour the cloud model.

In a causal development step, with the fix chosen after earlier results were seen, a calculator in which a model
writes out the causal fields and Python computes the answer got 4 of 30 new Corr2Cause items right, none wrong, and
declined 26. The bare model got none (no answer on all 30); no cloud model ran.

None of this is a final result. The final tests run in the beta.

## Related work

Checks at use time have precedents. NeMo Guardrails (Rebedea et al., 2023) adds rails that are "user-defined,
independent of the underlying LLM, and interpretable". Gao et al. (2023) find that "even the best models lack
complete citation support 50% of the time", which is why Shimmer checks quotes instead of trusting them. In
negotiation, Bianchi et al. (2024) show that tactics in the conversation, such as feigning desperation, change
outcomes.

## A note on fine-tuning

Two of the local models carry pinned LoRA adapters trained on 4-bit copies (QLoRA): the producer and the auditor,
whose checkpoint did not pass its quality gates. The judge runs the base Phi-4.

## Next

Two hypotheses: stating the effects between a party's variables may let Shimmer catch indirect breaches of a red line,
and showing how a concession in one round shapes the next may make advice more strategic. The beta also adds a check
that every output makes sense to a person and every reason is tied to its own output and the item.

Code, results and caveats: the GitHub repository, its README and docs/RESULTS.md.

---

**References**

- Bianchi, F., et al. (2024). How Well Can LLMs Negotiate? NegotiationArena Platform and Analysis. ICML 2024.
  arXiv:2402.05863.
- Cho, D., Tice, C., Hogan, B., Batra, H., Radmard, P., Zhao, J. and Shadbolt, N. (2026). Constitutional Midtraining:
  Content Presence Drives Alignment Gains. arXiv:2607.26654.
- Gao, T., Yen, H., Yu, J. and Chen, D. (2023). Enabling Large Language Models to Generate Text with Citations.
  EMNLP 2023. arXiv:2305.14627.
- Rebedea, T., et al. (2023). NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable
  Rails. EMNLP 2023 System Demonstrations. arXiv:2310.10501.
