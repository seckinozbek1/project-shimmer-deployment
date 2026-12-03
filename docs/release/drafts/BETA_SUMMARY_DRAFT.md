# Shimmer v1.0-beta, short summary (draft, not published)

Date: 3 December 2026. Commit: 935d6673 (tag v1.0-beta, annotated, made locally after the gate; no public push without the operator's push word). Version 1.0.0b1.

What it is: Shimmer reviews documents against rules a person writes down and advises on negotiation drafts. Code decides what it can compute, a model's own words stay marked as not checked, and proposed changes come back as a Word file with tracked changes. Privacy outranks every other rule.

What the beta did: froze the code; made quote-checked Shimmer the named system (a Python check that each quote appears word for word, the bare open model's answer where it does not hold); added the negotiation advisor's position blocks and a coherent-advice variant (off as shipped); added assembled advice documents; a Turkish guide and desk; keyless local desk; rented-machine tool fixes. Rules added on 3 December: 30 (reasonable rationale read by two blind readers), 31 (justified abstention bonus, v1.0), 32 (smoke gate before every paid run).

Gate: 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds, A10, 63 minutes, 1.35 USD.

Figures (each with its Shimmer version, none compared across versions; newest first):
- Coherent advice, dev36 rerun C2: TO_FILL_C2.
- Coherent advice, dev36 C1 (new Shimmer `8b0e1adb`, 26 items): scorer (a) 0.575, (b) 0.575, (d) 0.717, (g) 0.177; the development bar was not met. Before the fix (`814ce7f8`): (a) 0.617, (b) 0.625, (d) 0.392. Cloud (a) 0.783, (b) 0.792, (d) 0.833; B1 (a) 0.350, (d) 0.283. Blind reading (three readers, yes of 26, a to e): C1 25, 5, 16, 13, 4; before the fix 0, 13, 0, 19, 6; B1 0, 9, 0, 9, 4; cloud 0, 23, 9, 20, 12. C1 gives one coherent advice far more often, but is judged less logical and less often on the right source than before the fix.
- Causal, constrained-decoding fix: TO_FILL_CAUSAL_CONSTRAINED (development step, not a registered result).
- Causal, fix1: TO_FILL_CAUSAL_FIX1 (development step, not a registered result). Interim form-fault counts: 16 of 25 (CLadder) and 14 of 24 (Corr2Cause); root cause, the model does not keep the field contract.
- Negotiation pilot kappa: TO_FILL. Negotiation validation: TO_FILL. SciTab development: TO_FILL. ContraDoc development: TO_FILL.
All on development material; none shows accuracy on unseen documents.

Not in the beta: final tests, larger negotiation sets, clean install from the README alone, the justified-abstention bonus (v1.0); credentials and desk access key (v1.1). The live session, the review interface check and the Lambda file system will be discussed with the operator after the release.
