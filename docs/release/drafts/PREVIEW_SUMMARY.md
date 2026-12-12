# Shimmer research preview (v0.9-preview), short summary (draft, not published)

Code freeze: 3 December 2026; text filled on 4 December 2026. Package version 0.9.0, tag v0.9-preview, created at the public export commit on 4 December 2026; the code was gated at commit 935d6673. Replaces BETA_SUMMARY_DRAFT.md, which stays as record (D-1374).

What it is: Shimmer reviews documents against rules a person writes down and advises on negotiation drafts. Code decides what it can compute, a model's own words stay marked as not checked, and proposed changes come back as a Word file with tracked changes. Privacy outranks every other rule.

What the preview did: froze the code; made quote-checked Shimmer the named system (a Python check that each quote appears word for word, the bare open model's answer where it does not hold); added the negotiation advisor's position blocks and a coherent-advice variant (off as shipped); added assembled advice documents; a Turkish guide and desk; keyless local desk; rented-machine tool fixes. Rules added on 3 December: 30 (reasonable rationale read by two blind readers), 31 (justified abstention bonus, the beta), 32 (smoke gate before every paid run).

Gate: 636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds, A10, 63 minutes, 1.35 USD.

Figures (development readings, each with its Shimmer version, none compared across versions; newest first):
- Negotiation advice, dev36, 26 items, automatic (a), (b), (d): C3 0.558, 0.558, 0.733; C2 (`ce57a0e1`) 0.558, 0.583, 0.683 (its line asked (d) at least 0.70, not held); C1 (`8b0e1adb`) 0.575, 0.575, 0.717. Blind reading (yes of 26: coherent, logical, right source, reasonable rationale): C3 26, 4, 11, 4; C2 23, 5, 9, 4; before the fix 12, 10, 19, 6; from the earlier reading, cloud 24, 22, 15, 12 and bare model 23, 6, 6, 4. C3 did not pass its lines (logical at least 9, reasonable at least 6); all its guards held. Reader drift is large, so a sturdier paired reading is planned for the beta. Shimmer is 12 to 17 points behind the cloud on the automatic scores; the project line is at most 10.
- Causal: fix2 on 30 new Corr2Cause items, causal calculator 4 right, 0 wrong, 26 no answer; quote-checked Shimmer 4; bare model 0. Fix1: CLadder calculator 12 of 60, quote-checked 20; Corr2Cause 12 and 13. CLadder with the background sentence, bare model only: 26 of 144 against 35 of 144, fewer answers (p 0.016), not more accurate (p 0.20). No cloud result on the causal sets.
- ContraDoc n41: official 6, 6, 8 (Shimmer, bare, cloud) stand; the sentence splitter is the likely cause of the gap on 2 documents; a fix is built but not yet measured (a beta item).
- Negotiation pilot kappa, negotiation validation, SciTab larger set: not measured in this release.
All on development material; none shows accuracy on unseen documents.

Spend: about 748 USD of the 765 USD ceiling for rented machines.

Not in the preview: final tests, larger negotiation sets, clean install from the README alone, the justified-abstention bonus (the beta); credentials and desk access key (1.0). The live negotiation simulation is the first task of the beta, run on the preview version.
