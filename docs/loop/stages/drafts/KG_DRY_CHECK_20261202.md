# Knowledge graph dry check, 2 Dec 2026 (G-20261202-1255, D-1162)

Written 2026-12-02 about 13:05 +0300 by a lead helper. Free: no model, no embedding, no rented machine, no spend.
Code at kg/on c9fec099 (worktree .claude/worktrees/kg-on). Script:
<USER_HOME>\AppData\Local\Temp\claude\98615fb4d64ceccf\24c8e1ad-f356-485a-b9b1-6599badd8dfe\scratchpad\kg_dry.py.

## 1. What the graph is and which step reads it

- The run-time graph is scripts/doc_graph.py. It is built in memory from the document under review alone, never
  from ontology/stores/ or ontology/versions/, and discarded with the run.
- Nodes: the document's units (pairing_map.split_units) and their passages (passage_pairs.document_passages).
- Edges, structural only: child (a unit under a shallower heading), sibling (neighbours under the same parent),
  reference (one unit names another's label under config/relation_patterns.json), contains (unit to passage).
- Proposals (doc_graph.propose): unit pairs ranked by fewest edges, and for each the single best cross-unit
  passage pair by the ranker's similarity (embedding cosine in a real run, shared rare words without vectors).
  A graph proposal is therefore always a pair of passages from two different units.
- Mixing (passage_pairs.mix, lines 426 to 445): of the 40 judged places, at most graph_pairs (10) go to graph
  proposals the ranker did not already pick; the rest are the ranker's best.
- Building the graph and proposing pairs is Python only. Only the passage choice inside a unit pair uses the
  ranker's vectors when they exist.
- The only reader is the ContraDoc passage pair step (consumer passage_pair_step, passage_pairs.prepare). No
  other step and no prompt reads the graph.

## 2. The shared ontology store

ontology/stores/graph.json was last written on 12 Sep 2026. It holds 2 nodes and 1 edge, the same as on 29 Nov.
The run-time graph does not read it at all (doc_graph.py docstring and code). The store's size has no bearing on
the KG run.

## 3. Checks

Checks 810 to 816 pass when run singly in the kg/on worktree (KG helper, 12:3x today, recorded in DECISIONS Note
12:51). Check 809 fails there by design: its first assertion is that the shipped switch is off. On the lead branch
the switch ships off, and 809 to 816 hold. Not run again for this note.

## 4. Dry check on development documents

Material: the 15 ContraDoc development documents of external/s05/DEV_contradoc_full/build/out (document text
only, context/<id>.md; no label, key or reply opened). Names that occur under external/s05/NEW_CD_FRESH60 or
external/s05/BETA_CD_VAL were excluded; none of the 15 matched. Five were taken in SHA-256 order of their ids.
Both sides use the word ranker (no vectors), so the comparison is like for like, but it is not the embedding
ranker of a real run (section 5).

| Document | Units | Passages | Edges (sibling / contains) | Graph proposals | Graph-only (not in the ranker's 40) | Places given (cap 10) | Judged 40: ranker / both / graph |
|---|---|---|---|---|---|---|---|
| 57f31a21db87 | 1 | 61 | 0 / 61 | 0 | 0 | 0 | 40 / 0 / 0 |
| a59bb9afa98c | 1 | 60 | 0 / 60 | 0 | 0 | 0 | 40 / 0 / 0 |
| ac73e39d6cc2 | 6 | 44 | 5 / 44 | 3 | 0 | 0 | 37 / 3 / 0 |
| c24fcd8c0a37 | 8 | 53 | 7 / 53 | 10 | 5 | 5 | 30 / 5 / 5 |
| 0436316e6bb3 | 1 | 38 | 0 / 38 | 0 | 0 | 0 | 40 / 0 / 0 |

No child and no reference edges occurred: the multi-unit documents have their units at one heading level, and no
unit names another's label under the declared patterns.

Unit counts over all 15 development documents: 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 6, 6, 6, 8, 8. Ten of the fifteen
are a single unit. A single-unit document has no unit pair, so the graph proposes nothing on it under any ranker,
embedding included.

## 5. What could not be compared

- The embedding ranker: a real run ranks by embedding cosine, and the graph picks its passage pair inside a unit
  pair by the same vectors. Loading the embedding model on the laptop is not allowed (Seckin 12:37), so the
  graph-only count under embeddings is not known. The zero on single-unit documents does not depend on it. On
  multi-unit documents the graph-only count can differ from the word-ranker figure in either direction, capped at
  10 a document.
- No stored off-path pair list was used: the earlier runs' pairing rows sit next to model replies, and reading
  pair ids from them was not needed for this question.
- The fresh60 set's unit structure is not known: it is a sealed set and was not opened.

## 6. Verdict and what it means for the paid run

Verdict: near nothing. On the 5 development documents the graph added 5 judged pairs, all on one document (8
units). On single-unit documents, two thirds of the development side, it cannot add anything.

For KG_ABLATION_PREREG_20261202.md: its outcome 1 needs at least 10 of the 60 documents with a judged graph-only
pair, else "not a test of the graph". If fresh60 is like the development side (about a third multi-unit, and not
every multi-unit document yields a graph-only pair), that minimum may well not be met, and about 11 USD would buy
a "not a test" reading. A free step before spending: role B counts the units of each fresh60 document with
pairing_map.split_units (structure only, Python, no model, counts only to the lead) and, without vectors, the
graph-only proposals per document as above. If fewer than about 15 documents have more than one unit, the paid run
is not worth its money as pre-registered. No rented launch is needed for this check.
