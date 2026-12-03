"""Free structure count for the knowledge-graph ablation (D-1167, KG_DRY_CHECK_20261202.md): per document, the
run-time graph's unit count, inter-unit edge count, graph proposals and graph-only proposals against the
word-overlap ranker's top `limit` pairs. Python only: no model, no embeddings, no vectors (the ranker and the
graph's passage choice both use shared rare words, as in the dry check). Prints counts only, keyed by the first
12 hex characters of the SHA-256 of each document id; never a text, a label or a document id.

usage: py -3.12 -X utf8 kg_unit_count.py CODE_WORKTREE DOC_DIR EXPECT_N OUT_JSON

CODE_WORKTREE  a checkout holding scripts/pairing_map.py, passage_pairs.py, doc_graph.py and
               config/passage_pairs.json, config/ontology_runtime.json (graph_pairs is read from it).
DOC_DIR        one <document id>.md file per document, the document's text.
EXPECT_N       the number of documents the folder must hold (else exit 2, nothing written).
OUT_JSON       written once; refused if it exists (exit 2).

Decision rule (fixed before any count, KG unit count request): fewer than 15 documents with more than one
unit, or fewer than 10 documents with at least one graph-only proposal, reads "do not run"; otherwise "run".
"""
import hashlib
import json
import os
import sys

MIN_MULTI_UNIT = 15
MIN_GRAPH_ONLY_DOCS = 10
UNIT_KINDS = ("child", "sibling", "reference")


def count_document(text, doc_id, limit, max_passages, graph_pairs):
    import pairing_map
    import passage_pairs
    import doc_graph
    units = pairing_map.split_units(text, document_id=doc_id)
    items = passage_pairs.document_passages(units)
    graph = doc_graph.build(units, items)
    st = doc_graph.stats(graph)
    inter = sum(n for kind, n in st["edges"].items() if kind in UNIT_KINDS)
    row = {"units": st["units"], "passages": st["passages"], "inter_unit_edges": inter,
           "edge_kinds": st["edges"], "over_max_passages": len(items) > max_passages}
    if row["over_max_passages"]:
        row.update({"graph_proposals": None, "graph_only": None, "graph_places": None})
        return row
    ranked = passage_pairs.propose(items, limit, None)
    proposed = doc_graph.propose(graph, items, limit, None)
    taken = {(r["a"], r["b"]) for r in ranked}
    fresh = [q for q in proposed if (q["a"], q["b"]) not in taken]
    _pairs, places = passage_pairs.mix(ranked, proposed, limit, graph_pairs)
    row.update({"graph_proposals": len(proposed), "graph_only": len(fresh), "graph_places": places})
    return row


def summarise(rows):
    multi = sum(1 for r in rows.values() if r["units"] > 1)
    with_only = sum(1 for r in rows.values() if (r["graph_only"] or 0) > 0)
    verdict = "do not run" if (multi < MIN_MULTI_UNIT or with_only < MIN_GRAPH_ONLY_DOCS) else "run"
    return {"documents": len(rows), "multi_unit_documents": multi,
            "documents_with_graph_only": with_only,
            "graph_only_total": sum(r["graph_only"] or 0 for r in rows.values()),
            "graph_places_total": sum(r["graph_places"] or 0 for r in rows.values()),
            "over_max_passages": sum(1 for r in rows.values() if r["over_max_passages"]),
            "rule": "fewer than %d multi-unit documents or fewer than %d documents with a graph-only proposal: "
                    "do not run" % (MIN_MULTI_UNIT, MIN_GRAPH_ONLY_DOCS),
            "verdict": verdict}


def main(argv):
    if len(argv) != 5:
        print(__doc__)
        return 2
    wt, doc_dir, expect_n, out = argv[1], argv[2], int(argv[3]), argv[4]
    if os.path.exists(out):
        print("refused: %s exists" % out)
        return 2
    names = sorted(n for n in os.listdir(doc_dir) if n.endswith(".md"))
    if len(names) != expect_n:
        print("refused: %d documents, expected %d" % (len(names), expect_n))
        return 2
    sys.path.insert(0, os.path.join(wt, "scripts"))
    os.chdir(wt)
    cfg = json.load(open(os.path.join("config", "passage_pairs.json"), encoding="utf-8"))
    rt = json.load(open(os.path.join("config", "ontology_runtime.json"), encoding="utf-8"))
    limit, max_passages, graph_pairs = cfg["limit"], cfg["max_passages"], rt["graph_pairs"]
    rows = {}
    for name in names:
        doc_id = name[:-3]
        key = hashlib.sha256(doc_id.encode("utf-8")).hexdigest()[:12]
        if key in rows:
            print("refused: two documents share a 12-character id hash")
            return 2
        text = open(os.path.join(doc_dir, name), encoding="utf-8").read()
        rows[key] = count_document(text, doc_id, limit, max_passages, graph_pairs)
    summary = summarise(rows)
    doc = {"schema": "kg-unit-count-v1", "limit": limit, "graph_pairs": graph_pairs,
           "ranker": "shared rare words, no vectors", "summary": summary, "documents": rows}
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    for key in sorted(rows):
        r = rows[key]
        print("%s units %d passages %d inter_unit_edges %d graph_proposals %s graph_only %s graph_places %s"
              % (key, r["units"], r["passages"], r["inter_unit_edges"], r["graph_proposals"], r["graph_only"],
                 r["graph_places"]))
    print("summary " + json.dumps(summary, sort_keys=True))
    print("written %s SHA-256 %s" % (out, hashlib.sha256(open(out, "rb").read()).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
