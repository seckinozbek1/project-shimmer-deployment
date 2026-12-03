# Knowledge graph update curve: pre-registration DRAFT (27 November 2026)

Status: DRAFT, written 2026-11-27 15:00 +03:00 by a lead helper. Not committed, not frozen. No figure of this curve
has been read. It binds only once every TO_FILL is filled and the lead commits it before the first read.

Issue #336 (beta row 44). Decisions: D-981, D-985, D-1031, D-820, D-817 item 8, D-418 item 2 (D-S114), D-427.
Launch folder: external/s05/KG_CURVE_336 (README.txt there holds the steps, prices and blockers).

## 1. What is measured

- The update's held-out gain against the amount of new development material added to the knowledge graph, at three
  or more points (V105_PLAN_20261119 row C7; D-418 item 2: "the held-out gain against the number and kind of new
  documents").
- Without the network (D-820): the graph is updated by its deterministic builder from declared material; no GNN is
  trained, loaded or read.
- Points: k0 = the base graph (the reference), k1 < k2 < k3 = amounts of new material. Amounts and kind: TO_FILL.
- The task the gain is measured on: TO_FILL. The records do not name it. Today the graph is read by no review phase
  (scripts/ontology_reader.py lines 3 to 5; scripts/pipeline.py `_ontology_run_end` only rebuilds it), so a
  whole-system score cannot move with the graph and is not the measure. The candidates the records name are the
  deterministic relation baseline (scripts/relation_extract.py, #75) and the path-count link suggestion (D-819,
  D-820, #308: GOVERNED_BY MRR 0.73 to 0.75 on development graphs). The choice is made before this file is
  committed and written here with its reason.
- Metric: TO_FILL, fixed with the task (for the link suggestion, the redesign's MRR per relation on held-out
  edges; for the relation baseline, recall and precision against the declared development relations). Reported per
  point with a 95 percent interval over held-out graphs or documents, and the gain as point minus k0, paired.
- Repeats: TO_FILL (seeds or resamples of which new material is added at each amount).

## 2. The set: development data only

- Development material only (D-418 item 2). No benchmark key, no gate set, no frozen test set (read once after its
  freeze, D-983 standing rule), no run output (D-S112: the graph never learns from a run).
- New-material blocks: TO_FILL (ids and SHA-256).
- Held-out block: TO_FILL (ids and SHA-256). If the GNN synthetic graphs are used: only the declared validation
  block 970001 to 970020 (in distribution) is read as held-out; the regenerated development and long-range suites
  are never evidence (D-785 condition); 970021 to 970040 is reported only, as in D-776 step 3.
- Leakage: the new material and the held-out block are checked apart before use (GATE-LEAKAGE-A style, counts and
  ids only). Result: TO_FILL.

## 3. Target or description of a good result

- The records give no numeric target for this curve. D-418 item 2 says the update rule (trigger, minimum, target,
  stop) is SET FROM the measured curve, and names the target as coming "from D-S113 test 2", which has no figure in
  the records. So this step is DESCRIPTIVE: it reports the curve and derives the rule from it; it has no pass or
  fail bar, and no bar is invented here.
- What the records ask the result to give: a trigger, a minimum amount of material, a target and a stop for
  updates (D-418 item 2, #218), and the "what I have, what I lack" statement before an update (D-S114 item 3).
  How each is read off the curve: TO_FILL, written before the first read (for example, the minimum as the smallest
  point whose gain interval lies above zero, the stop as the first point whose added gain over the one before has
  an interval containing zero). If the lead fixes such a reading rule here, it is the rule; if not, the curve is
  reported as figures only.
- Limits written beside the result: three points of new material are a minimum (D-817 kept the full curve in
  scope); no network; development data only, so no claim about real documents.

## 4. Bound code and set hashes

- Bound commit: TO_FILL (the lead tip at writing, 4882fd08a358b8b5cf9ec8ee8aacfab9cae9fa18, has no curve pass; the
  bound commit is the one that adds it).
- Curve pass file SHA-256: TO_FILL.
- Graph builder (scripts/ontology_graph.py) SHA-256 at the bound commit: TO_FILL.
- Measured-task code SHA-256 at the bound commit: TO_FILL.
- Base graph k0 SHA-256: TO_FILL.
- New-material blocks SHA-256 (k1, k2, k3): TO_FILL.
- Held-out block SHA-256: TO_FILL.
- Provider inventory used for the forecasts: external/s05/KG_CURVE_336/inputs/provider_inventory.json, SHA-256
  FC540CFF1A285F62F7643DE8EA133A1F1725D4F4CCA67E6147C2A69BC62C34F5 (observed 2026-11-27T10:53 UTC).

## 5. Money

- Forecasts (tools/loop/step_cost.py): step 1 = seal 0.84 + P1 2.10 = 2.94 USD; step 2 = P2 2.66 USD; 5.60 USD in
  all (5.82 without the asset copy); worst case at the 1.5 x caps about 8.40. P1 and P2 workload minutes are an
  allocation of the D-981 envelope and are re-derived from the real pass before the money line.
- If the chosen task runs on the CPU (D-427: 0 USD), no rented step is used and this section lapses.
