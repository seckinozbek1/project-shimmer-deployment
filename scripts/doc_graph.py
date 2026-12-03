"""A run-scoped graph of the document under review, for relations mode (INFRA-058 draft, measurement
only; docs/loop/stages/drafts/ONTOLOGY_RELATIONS_AMENDMENT_DRAFT_20261129.md).

Built in memory from the document alone, never from ontology/stores/ or ontology/versions/, never
written to disk outside the run's own audit records, and discarded with the run.

    build(units, items)       nodes and edges: the units, their passages and the structural edges
    distances(graph)          {(unit a, unit b): fewest edges between them}, units in document order
    propose(graph, items, limit, vectors)
                              unit pairs ranked by fewest edges, ties in document order; for each,
                              the best pair of one passage from each unit by the ranker's similarity

Nodes are the units as pairing_map.split_units gives them and the passages as
passage_pairs.document_passages gives them. Edges are structural only:

    child      a unit and the unit its heading sits under (the nearest earlier unit whose heading
               is shallower, the preamble standing at the top)
    sibling    two units next to each other under the same parent
    reference  one unit's text names another's label under the operator's patterns of
               config/relation_patterns.json (relation_extract.extract_cross_references)
    contains   a unit and each of its passages

No edge comes from a word list or a meaning decision (WORDS-A); this module holds no vocabulary
and no pattern of its own. Deterministic: the same document gives the same graph and the same
proposals, whatever order its units were handed in.
"""

from __future__ import annotations

from collections import deque

import pairing_map
import relation_extract

# A module value so the proofs can point it at a fixture pattern file.
PATTERNS_PATH = None
CHILD, SIBLING, REFERENCE, CONTAINS = "child", "sibling", "reference", "contains"
UNIT_EDGES = (CHILD, SIBLING, REFERENCE)


def _depth(unit):
    """The heading depth of a unit's first line, 1 for the preamble (it stands under the document's
    title), None for a unit with no heading line (a row or a table block)."""
    if unit.get("kind") == "preamble":
        return 1
    first = str(unit.get("text") or "").lstrip().splitlines()[:1]
    match = pairing_map._HEADING.match(first[0]) if first else None
    return len(match.group(1)) if match else None


def _order(units):
    return sorted(units, key=lambda u: (u.get("index", 0), str(u.get("unit_id"))))


def build(units, items, patterns_path=None):
    """{units, passages, edges, warnings}: the document's nodes in document order and its edges,
    each {kind, a, b}, a before b in document order for unit edges."""
    ordered = [u for u in _order(units) if u.get("unit_id")]
    position = {u["unit_id"]: i for i, u in enumerate(ordered)}
    edges, seen = [], set()

    def add(kind, a, b):
        if a == b:
            return
        if kind != CONTAINS and position[a] > position[b]:
            a, b = b, a
        if (kind, a, b) not in seen:
            seen.add((kind, a, b))
            edges.append({"kind": kind, "a": a, "b": b})

    stack, last_child = [], {}
    for unit in ordered:
        depth = _depth(unit)
        if depth is None:
            parent = None
        else:
            while stack and stack[-1][0] >= depth:
                stack.pop()
            parent = stack[-1][1] if stack else None
            stack.append((depth, unit["unit_id"]))
        if parent is not None:
            add(CHILD, parent, unit["unit_id"])
        if parent in last_child:
            add(SIBLING, last_child[parent], unit["unit_id"])
        last_child[parent] = unit["unit_id"]

    patterns, _settings, warnings = relation_extract.load_patterns(patterns_path or PATTERNS_PATH)
    for ref in relation_extract.extract_cross_references(ordered, patterns):
        if ref["source"] in position and ref["target"] in position:
            add(REFERENCE, ref["source"], ref["target"])

    for item in items:
        if item.get("unit_id") in position:
            add(CONTAINS, item["unit_id"], "p%d" % item["index"])
    rank = {CHILD: 0, SIBLING: 1, REFERENCE: 2}
    between = sorted((e for e in edges if e["kind"] != CONTAINS),
                     key=lambda e: (position[e["a"]], position[e["b"]], rank[e["kind"]]))
    inside = sorted((e for e in edges if e["kind"] == CONTAINS), key=lambda e: int(e["b"][1:]))
    return {"units": [u["unit_id"] for u in ordered], "passages": [i["index"] for i in items],
            "edges": between + inside, "warnings": list(warnings)}


def distances(graph):
    """{(a, b): fewest unit edges between a and b}, a before b in document order, for every pair a
    path joins; a pair no path joins is left out."""
    near = {u: set() for u in graph["units"]}
    for edge in graph["edges"]:
        if edge["kind"] in UNIT_EDGES:
            near[edge["a"]].add(edge["b"])
            near[edge["b"]].add(edge["a"])
    order = {u: i for i, u in enumerate(graph["units"])}
    out = {}
    for start in graph["units"]:
        reach, queue = {start: 0}, deque([start])
        while queue:
            here = queue.popleft()
            for there in sorted(near[here], key=order.get):
                if there not in reach:
                    reach[there] = reach[here] + 1
                    queue.append(there)
        for there, steps in reach.items():
            if order[there] > order[start]:
                out[(start, there)] = steps
    return out


def ranked_unit_pairs(graph):
    """[(a, b, edges)] by fewest edges, ties in document order."""
    order = {u: i for i, u in enumerate(graph["units"])}
    return sorted(((a, b, d) for (a, b), d in distances(graph).items()),
                  key=lambda row: (row[2], order[row[0]], order[row[1]]))


def propose(graph, items, limit, vectors=None):
    """At most `limit` passage pairs the graph proposes, in its order: [{a, b, score, figures,
    graph_distance, units}]. For each ranked unit pair, the best pair of one passage from each unit
    by passage_pairs.propose over those two units' passages (the ranker's similarity: the cosine of
    `vectors` when given, else shared rare words); a unit pair with no such pair proposes nothing."""
    import passage_pairs
    by_unit = {}
    for item in items:
        by_unit.setdefault(item.get("unit_id"), []).append(item["index"])
    out, taken = [], set()
    for a, b, steps in ranked_unit_pairs(graph):
        if len(out) >= limit:
            break
        members = by_unit.get(a, []) + by_unit.get(b, [])
        if not by_unit.get(a) or not by_unit.get(b):
            continue
        sub = [items[i] for i in members]
        sub_vectors = [vectors[i] for i in members] if vectors else None
        for row in passage_pairs.propose(sub, len(sub) * len(sub), sub_vectors):
            first, second = members[row["a"]], members[row["b"]]
            if items[first].get("unit_id") == items[second].get("unit_id"):
                continue
            key = (min(first, second), max(first, second))
            if key not in taken:
                taken.add(key)
                out.append({"a": key[0], "b": key[1], "score": row["score"], "figures": row["figures"],
                            "graph_distance": steps, "units": [a, b]})
            break
    return out


def stats(graph):
    """Counts only: units, passages and edges by kind."""
    kinds = {}
    for edge in graph["edges"]:
        kinds[edge["kind"]] = kinds.get(edge["kind"], 0) + 1
    return {"units": len(graph["units"]), "passages": len(graph["passages"]), "edges": kinds,
            "warnings": len(graph["warnings"])}
