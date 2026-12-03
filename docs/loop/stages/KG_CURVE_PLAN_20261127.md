# Knowledge-graph update curve (beta row 44, #336, #218): Fable's plan, 27 November 2026

Planning only (Fable, read-only). It is approved or changed by two blind Opus agents before any code is written; see D-1035.

## 1. Task and metric
- The task is the path-count link suggestion, scored by GOVERNED_BY MRR on held-out edges.
- It is the only candidate with a recorded development figure and a held-out definition: D-819 gives 0.73 to 0.75. D-820 names it as a method that may be added to the graph, and puts #218 "without the network".
- The method is fitted, so more material can move it.
- The relation baseline (scripts/relation_extract.py) cannot serve:
  - its patterns are the operator's config, so the curve would be flat by construction;
  - its similarity arm needs an injected ranker;
  - by its own header it is unscored on any corpus.
- Reported per point: GOVERNED_BY MRR, and the paired gain against k0 with a 95 percent interval over the held-out graphs.

## 2. Points
- k0 is the method fitted on a declared base block. k1 < k2 < k3 add declared synthetic development graphs.
- The records give no amounts. Proposed: a doubling series of +10, +20 and +40 graphs, with 5 seeds for which graphs are added (D-819 used 5 seeds and 40 graphs).
- Only one kind of material is covered. D-418's "kind" axis is written down as not covered.
- The held-out block 970001 to 970020 is recorded as unopened (D-819), and opening it here would spend it. Proposed instead: a fresh generator block with disjoint seeds, declared as development.
- Limit, under D-785: the templates are shared, so any gain is in-distribution only.
- Leakage: ids and seeds are disjoint, and a graph content-hash check runs across the base, added and held-out blocks. Counts only.

## 3. Machine
- The run is on the laptop CPU, at 0 USD: V105_PLAN row C7 says "laptop only, 0 USD", and D-427 prices the calibration at 0 USD on the CPU.
- The work is small graphs, path counting and a logistic fit, about 20 fits in all.
- Condition: time the fixture first, and run only while free RAM is above the floor.
- If the run stays on the CPU, the launch folder external/s05/KG_CURVE_336 and the "about 6 USD" of D-981 in the floor both lapse. That needs a record line.

## 4. Minimal code
- benchmark/baselines/kg_curve_pass.py (new): fits the method at each k, scores the held-out block, and writes per-point JSON with hashes.
- The path-count method is ported from lane/gnn-redesign (499c7e7b). It is not in scripts/ontology*.py on the lead.
- A fixture proof, registered as a gate check. It shows:
  - a planted signal gives a rising curve;
  - a shuffled-label control gives a flat one;
  - an overlap between blocks is refused.
- docs/loop/stages/KG_CURVE_PREREG_20261127.md is filled and committed.

## 5. Pre-registration: descriptive, with no bar
The records give no target. The reading rules are fixed before the first read:
- minimum: the smallest k whose paired gain interval lies above zero;
- stop: the first k whose added gain over the previous point has an interval containing zero;
- trigger: at least the minimum amount of new declared material;
- target: not set, since the records give no figure.

If no interval lies above zero, the result reads: "no update rule supportable at these amounts". No claim is made about real documents or the review system, because nothing consumes the graph (scripts/ontology_reader.py).

## 6. What would make this plan wrong
- The #218 or #336 issue text names a task or metric.
- #308 is meant to own this measurement.
- The lane code needs numpy or sklearn that the gate's Python lacks.
- "Update" in D-418 means material added to the store that scripts/ontology_graph.py builds from, not to the fit set.
- The generator cannot produce a fresh disjoint block.
- k0 is already at its ceiling, so the curve would be flat.
