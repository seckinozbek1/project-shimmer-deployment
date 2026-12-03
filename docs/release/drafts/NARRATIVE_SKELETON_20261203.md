# Shared narrative skeleton (approved by Seckin 19:00, 3 December 2026; D-1342, G-20261203-1901)

This skeleton applies to the closing texts now, and to Medium, README and the slide deck when he gives the word.

1. **Problem.** Placing values through training (constitutional midtraining) weakens under in-context pressure and conflict. Source: Cho et al., "Constitutional Midtraining: Content Presence Drives Alignment Gains", AAAI-27 AI Alignment Track (Oxford CS, Institute for Ethics in AI). Cite only what the paper itself says, checked against the paper before use.
2. **Thesis.** Oversight from outside the model, at the moment of use, closes this gap. The structure is given explicitly from the start (the party's red lines, the sources in the document, what affects what), and every piece of advice is tied to a reason and a source.
3. **Measure.** The Shimmer negotiation benchmark, which measures behaviour under pressure.
4. **Evidence.** This evening's dev36 C2, CLadder (with the background sentence) and Corr2Cause results, then the full beta measurement.
5. **Direction.** Indirect breaches of a red line, and building causal structure from text (Seckin's hypotheses, D-1340 and D-1341).

**Tone.** Academic restraint, without giving up on ambition:
- Every claim rests on a number or a source.
- Weak beta figures are not written on public pages (the 1 December rule).
- No "first in Turkey" style claim without a search.

## Medium step addition (D-1343, G-20261203-1904)

The Medium step starts on his word. It adds a literature pass:
- review the citations already in Medium;
- run a fresh search over causal agents and causal inference with LLMs, LLM negotiation agents, use-time oversight, and the persistence of alignment (the Oxford AAAI-27 paper included, but not alone);
- rewrite the literature part with the new citations.

Every citation must match what the source itself says, verified against the source. No separate tool (such as PaperOrchestra) and no Shimmer is used for this.

## Citation check (19:56, the literature pass, MEDIUM_LITERATURE_20261203.md, commit d964f687)

Cho et al. is arXiv:2607.26654 (July 2026; Oxford CS and the Institute for Ethics in AI). No page found confirms the AAAI-27 venue, so it is cited as an arXiv preprint until the acceptance is found. What the paper says: constitutional midtraining made alignment more durable. "This durability did not extend to settings that required active resistance to in-context pressure or conflict, where the advantage attenuates after SFT." So item 1 is worded inside the paper: the training advantage attenuates under in-context pressure and conflict. It does not say that trained values give way in general. Shimmer's use-time check is presented as a complement to such training, not as a fix for a failure the paper reports.

## Final update pass rule (D-1350, G-20261203-2009)

In the last pass over README, Medium, the LinkedIn project section and the slide deck, only two things change:
1. changed figures;
2. parts that certainly point to the old state.

An uncertain part is not changed: it is listed for Seckin. No text is rewritten. Every change is listed on one line.
