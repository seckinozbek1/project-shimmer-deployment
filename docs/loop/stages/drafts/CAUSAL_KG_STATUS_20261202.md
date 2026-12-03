# Causal benchmarks and knowledge-graph ablation: status, gaps, cost (2 December 2026)

Written 2026-12-02 by a lead helper for G-20261202-1238 (D-1160). Read only: DECISIONS.md, docs/loop/stages,
issues #306, #309, #312, branch lane/causal-beta, config/ontology_runtime.json. Nothing was edited, launched or spent.

## 1. The four causal fixes (D-833 items 1 to 4; KARAR 2 put them before the CLadder and Corr2Cause measurements)

| Fix | Issue | State | Evidence |
|---|---|---|---|
| Source vs proposal difference check | #309 (open, v1.0-beta) | Built as an additive post step, threshold 0.999 from its accuracy pass, shipped off; not wired into pipeline.py (a bound change) | D-847, DECISIONS line 8551 (check 689), D-855; tools/diff_check.json enabled false |
| Party, interests, opposing position, round history in the negotiation prompt | #310 (closed) | Done in the alpha, in the negotiation prompt since round 2 | D-845, D-847; closed as done (line 9470) |
| Reasoning field (mechanism and expected effect per change) | #311 (closed) | Done in the alpha | D-845; closed as done |
| Counterfactual step (other parties' tables and the acceptance rule in the prompt) | #312 (open, v1.0-beta) | Not built | G-20261127-1445: "its measure rides the new sets". Attempt 4's retrieval arm brings red lines and earlier drafts, not the acceptance rule |

So 3 of 4 are built (one of them shipped off), and #312 is not. Under KARAR 2, strictly, the causal measurements wait for #312.
The 30 Nov cloud-only reference read was approved anyway ("Hepsine evet", G-20261130-1329), and CLadder and Corr2Cause
do not use the negotiation prompt, so #312 does not change what they measure. Whether the wait still holds for the local
arms is Seckin's call (question Q2 below).

## 2. CLadder and Corr2Cause harness

| Part | State |
|---|---|
| Adapters and loaders | Built: benchmark/adapters/cladder/adapter.py, benchmark/adapters/corr2cause/adapter.py, compare.py; the causal engine scripts/causal_engine.py (fields filled by the model, the answer computed by Python), causal_probe.py (draw, judge, scorer), causal_probe_cloud.py (the cloud arm runner); checks in causal_engine_checks.py and causal_probe_checks.py. All on branch lane/causal-beta (tip c5c18f93), NOT on the lead branch. |
| Pre-registration | FINAL on lane/causal-beta: docs/loop/stages/CAUSAL_PROBE_BETA_PREREG_20261130.md (c5c18f93). The cloud reference column only: 294 questions (CLadder 144 of 432 drawn, Corr2Cause 150 of 300 drawn from the development split), 4 API parts under 4.99 USD each, about 3.5 USD expected, 17.64 worst case, inside a 20 USD API reserve. No target and no result word for the cloud column. |
| Data | Not downloaded yet. Role B downloads it (H17: the lead holds no items or keys): CLadder v1 from the MIT repository at pinned commit 3d2d1169, Corr2Cause from the authors' Edmond record (CC0 1.0), development split only. Request ready: docs/loop/stages/drafts/REQUEST_ROLE_B_CAUSAL_PROMPTS.md (6daddd31). |
| Licences | CLadder v1 MIT (no v1.5 data licence found, so v1 is used); Corr2Cause CC0 1.0 (D-362 line 3516). |
| Leakage proof | Blocked: the two 9 Nov leakage fingerprint files are gone from the laptop (their sources remain). One must be rebuilt on a rented machine through the embedding route (under 5 USD), the other on the laptop (FOR_SECKIN 30 Nov 13:47). This is why role B never ran and nothing was read. |
| Scorer | Built: causal_probe.py judge with the adapters' scorers. CLadder accuracy (refusal counts wrong, Wilson 95 percent); Corr2Cause F1 of the valid class with a bootstrap interval. Role C scores once. |
| Stored figures | None. No cloud, B1 or Shimmer figure exists for either set. |
| Merge state | lane/causal-beta is not merged into lead/night-20261119. Its base 4b9082c2 is in the frozen commit e9cccd28. Its gate checks are numbered 818 and 819, which clash with QUOTE-CHECKED-A's 818 to 821 now on the lead branch, so they must be renumbered at merge. |

Quote-checked Shimmer on these sets: not defined today. The (d) rule composes the pipeline's review labels with B1 on
documents with quotable passages. On CLadder and Corr2Cause the "Shimmer way" of the plan is the causal engine (fields
plus Python), not the pipeline. A fair counterpart, to be pre-registered before any read: the engine's computed answer
when it computes one, B1's answer when the engine refuses (the fallback half of (d)); the quote half has no clear meaning
here, since the question carries its own premises. This needs a dated decision (Q3).

## 3. Knowledge-graph on/off switch

| Part | State |
|---|---|
| Amendment | INFRA-058 ratified by Seckin on 29 Nov ("INFRA-058 evet: ilişki modu yalnız ölçüm için ... Varsayılan kapalı; grafikli ölçüm koşusu şimdi yapılmaz, ne zaman koşacağına Seckin karar verir", D-1096) and appended (67b725df, rebuilt as ca808888, D-1095 and lead line 10698). |
| Code | Relations mode merged 6a80c276 (wed/graph-relations 9647b7b4), in the frozen commit e9cccd28 (checked: ca808888 and scripts/ontology_runtime.py are in it). Checks 809 to 816 PASS (rented gate ROUTE_GATE_G_9647b7b4). |
| Switch | config/ontology_runtime.json: mode off, consumers [], delta_id null, graph_pairs 10. Only the operator changes this file. Relations mode needs delta_id naming the amendment and consumers [passage_pair_step]; gnn is refused. |
| Scope | ContraDoc's passage pair step only (rules declaring [compare: passages]). No graph in SciTab or negotiation (D-1096 answer 2). |
| Evidence gap | graph_pairs 10 of 40 has no evidence under it (OPEN_ITEMS, D-1096 progress line). It must be declared in the pre-registration before any graph-on read. |
| Stored figures | Graph-off figures exist for ContraDoc: contradoc_val34 (beta reading, D-1114 line 10914) and np_cd fresh60 (NEWPOOLS, all four arms, B1 0.783). No graph-on run exists. |

What an ablation run needs: (1) Seckin's word that the graph-on measurement may run now, since D-1096 left the timing
to him. His 12:26 "Ya o yap" reads as that, but the lead should record it as such through the supervisor. (2) One
config-only commit on top of e9cccd28 with the switch in relations mode (delta_id INFRA-058, consumers
[passage_pair_step], graph_pairs 10), written by or for the operator. (3) A short pre-registration: the same items as
an existing graph-off run, graph-on B3 only (B1 does not touch the graph, so the stored B1 replies compose (d) again),
graph_pairs fixed, paired McNemar on (d) graph-on vs (d) graph-off, labelled as a seen-set ablation. (4) One light run
of B3 at that commit with --component (QUOTE-CHECKED-A: its B1 arm is recorded).

## 4. Missing, cost and time

Rates (DECISIONS, measured): B3 about 208 s an item, B1 about 220 s an item (SEM-TAB light runs). Causal B1 and engine
calls about 12 to 15 s a call (plan section 7, L4a). Setup about 490 s a machine. A10 at 1.29 USD an hour, guard
factor 1.3. ContraDoc B3 time on the light path is not measured: 208 s is used as the estimate (ContraDoc documents
are longer, so this may be low).

Money: spent about 663.5; plus attempt 4 about 16.5 and the adapter B1 run about 4.5 gives about 684.5; the limit is
730; with 10 kept in reserve, about 35.5 USD is free. The active-learning round asks about 15, which leaves about 20.5.

| Item | Exists | Missing | Expected USD | Guard USD | Time to a figure |
|---|---|---|---|---|---|
| A. Causal cloud reference (294 questions) | Prereg FINAL, runner, scorer, role B request | Leakage fingerprints rebuilt (rented embedding under 5, plus laptop); role B session (download, draws, prompts files); role R run; role C score | API about 3.5 (worst 17.64), in the Claude API allowance with its 20 USD causal reserve (G-20261130-1646), not the rented 730; plus about 1 to 2 rented for the fingerprint | API 19.96 caps; rented cap 5 | about 4 to 5 hours (fingerprint 1, role B 1, 4 API parts about 1, scoring 0.5, waits) |
| B. Causal local arms, B1 and the engine way, on the same 294 questions | Engine, adapters, plan section 7 forecast | Its own pre-registration (the plan's local section 5 primaries plus a dated (d)-analogue); light path staging of two replay passes on one model load (role B builds the prompts); merge of lane/causal-beta with check renumbering | 588 calls x 15 s on 2 A10: about 1.3 h each, about 3.4 | about 4.4 | about 3 hours after A's role B step (prereg and reviews 1, run 1.5, scoring 0.5) |
| B'. Same, all 732 drawn items | as B | as B | about 1,464 calls: about 7.9 | about 10.3 | about 4 hours |
| C. Knowledge-graph on vs off, ContraDoc np_cd fresh60 (60 documents) | Mode built, ratified, in e9cccd28; graph-off B3 and B1 stored | Seckin's run word recorded; config-only commit with the switch on; prereg with graph_pairs; one B3 light run | 3 A10, 20 documents each: about 85 billed minutes each, about 5.5 | about 7.1 | about 2.5 hours (prereg and reviews 1, run 1.5) |
| C'. Same on contradoc_val34 (34 documents, the beta set) | as C | as C | 2 A10: about 3.3 | about 4.3 | about 2.5 hours |

What fits in about 20.5 USD after the active-learning round: A (rented part about 2) + B (about 3.4) + C (about 5.5)
is about 11 USD expected, about 16 at guard figures. That fits, and leaves about 4.5 in hand. B' in place of B (about
7.9) still fits at expected figures (about 15.5), but not at guard figures together with C (about 21.7). C and C'
together are not needed; C is the larger and less-seen set.

## 5. Recommended order, and what starts now

1. Negotiation attempt 4 keeps first priority (its code is being built now; run about 15:00 to 16:30).
2. Start now, without Seckin (already approved on 30 Nov): rebuild the two causal leakage fingerprints (the rented
   embedding launch under the 5 USD step pre-approval, and the laptop one) and then the role B causal prompts session
   (REQUEST_ROLE_B_CAUSAL_PROMPTS.md, bundle c5c18f93). This unblocks A and B together, and costs about 1 to 2 USD.
3. Start now, free: draft two short pre-registrations: (i) the causal local arms (B, with the engine-or-B1 counterpart
   of the quote-checked system), and (ii) the graph ablation (C, np_cd fresh60, graph_pairs 10 declared, paired on (d)).
   Each gets the two blind Opus reviews.
4. A, the causal cloud read: launch as soon as role B hands back the prompts files (API parts, each with its evet line
   already given 30 Nov; the runner still needs the "Seckin: evet (time)" heading for this run in FOR_SECKIN, which the
   supervisor writes).
5. C, the graph ablation: after Seckin's run word is recorded and the switch commit exists; it runs beside attempt 4's
   scoring, not before attempt 4's launch.
6. B, the causal local arms: after A's prompts files exist and Q2 and Q3 are answered; the merge of lane/causal-beta
   (with checks 818 and 819 renumbered) comes first.

## Questions for Seckin (through the supervisor; recommendations given)

- Q1. Graph-on measurement: does "Ya o yap" (12:26) mean the graph-on run may go now? Recommendation: yes, on np_cd
  fresh60, graph_pairs 10, about 5.5 USD.
- Q2. Does KARAR 2 (fixes 1 to 4 before the causal measurements) still hold for the local arms while #312 is not built?
  Recommendation: no for CLadder and Corr2Cause, since #312 changes only the negotiation prompt; #312 stays a beta item
  measured on negotiation.
- Q3. On the causal sets, is "quote-checked Shimmer" the engine's answer with B1 as fallback when the engine refuses?
  Recommendation: yes, pre-registered as a dated decision before any read, and named "engine with B1 fallback" in
  every table, not "quote-checked".
