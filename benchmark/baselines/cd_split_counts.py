#!/usr/bin/env python3
"""The no-space cut count and the pair coverage of a run, per document class, counts only
(CONTRADOC_NEWSHIMMER_PREREG_20261203 section 5, "No-space cut count" and the declared descriptive lines; D-1277
review B2).

The pair step saves, on each of a document's passage pair rows in audit/pairing_map.json (D-1277), `split` (the split
stamp with `no_space_cuts`, the passages that end at a cut only the no-space rule found) and `coverage` (passages,
limit, pairs, neighbour_pairs, adjacent_pairs, ranked_pairs, passages_in_no_pair). This reads those rows and sums them
by the class of each document. The class of each document is given by role B's scorer in a file
{document id: class}; this tool opens no key and decides no class.

    py -3.12 -X utf8 benchmark/baselines/cd_split_counts.py --runs RUNS --classes CLASSES.json --out REPORT.json

RUNS is a folder of <document id> run folders; each must hold exactly one audit/pairing_map.json, whose entry for
the document (or the whole map when it is not keyed by document) holds `passage_pairs`. Every row of a document must
carry the same `split` and the same `coverage` (one preparation a document), else the document is refused. Each
document's stamp, less its no_space_cuts, must equal the split read: the one named with --split (JSON
{rule, no_space_min_letters}) or passage_pairs.split_stamp() of the shipped config; a rule passage_pairs does not
know, another split and rows with no stamp (the old split) are refused, so cuts of different splits are never summed.
Per class: documents, documents with pair rows, documents with no pair rows, the stamps seen, no_space_cuts (sum, median, documents with at least one), and coverage (passages, pairs,
passages_in_no_pair, documents at their limit, the largest limit). Prints counts only, never a document id, a class
of a single document or any text; writes one JSON report and refuses to overwrite it.

Exit: 0 written; 3 refused.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

SCHEMA = "cd-split-counts-v1"
PAIRING_MAP = ("audit", "pairing_map.json")
ROWS_KEY = "passage_pairs"


class Refused(Exception):
    pass


def document_rows(run_dir, document_id):
    """The passage pair rows of one document's run folder, or None when the run has none."""
    found = sorted(Path(run_dir).rglob(PAIRING_MAP[-1]))
    found = [p for p in found if p.parent.name == PAIRING_MAP[0]]
    if not found:
        return None
    if len(found) > 1:
        raise Refused("a run folder holds more than one pairing map")
    try:
        value = json.loads(found[0].read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Refused("a pairing map cannot be read")
    if not isinstance(value, dict):
        raise Refused("a pairing map is not an object")
    entry = value.get(document_id) if isinstance(value.get(document_id), dict) else value
    rows = entry.get(ROWS_KEY)
    if rows is None:
        return None
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise Refused("a document's passage pair rows are not a list of objects")
    return rows


def document_counts(rows):
    """{split, coverage} of one document: the one value its rows share (None where no row carries it)."""
    out = {}
    for key in ("split", "coverage"):
        values = [json.dumps(r.get(key), sort_keys=True) for r in rows]
        if len(set(values)) > 1:
            raise Refused("a document's rows carry different %s values" % key)
        out[key] = rows[0].get(key) if rows else None
    return out


def expected_split(named=None):
    """The split every document must carry: the one named on the command line (a JSON object) or, when none is,
    passage_pairs.split_stamp() of the shipped config. A rule passage_pairs does not know is refused."""
    import passage_pairs
    if named is None:
        stamp = passage_pairs.split_stamp()
    else:
        try:
            stamp = json.loads(named)
        except ValueError:
            raise Refused("the named split is not JSON")
    if not isinstance(stamp, dict) or set(stamp) != {"rule", "no_space_min_letters"}:
        raise Refused("the named split is not a {rule, no_space_min_letters} object")
    if stamp["rule"] not in (passage_pairs.SPLIT_ENDS, passage_pairs.SPLIT_NO_SPACE):
        raise Refused("the named split's rule is not one passage_pairs knows")
    return stamp


def check_split(split, expected):
    """Refuse a document whose rows carry no split stamp, an unknown rule or another split than `expected`."""
    import passage_pairs
    if split is None:
        raise Refused("a document's pair rows carry no split stamp (made under the old split)")
    if not isinstance(split, dict):
        raise Refused("a document's split stamp is not an object")
    if split.get("rule") not in (passage_pairs.SPLIT_ENDS, passage_pairs.SPLIT_NO_SPACE):
        raise Refused("a document's split rule is not one passage_pairs knows")
    if {k: v for k, v in split.items() if k != "no_space_cuts"} != expected:
        raise Refused("a document was split under another split than the one read")


def summarise(per_document):
    """Per-class counts of [(class, rows or None, counts or None)]; every counted split is the checked one."""
    classes = {}
    for cls, rows, counts in per_document:
        c = classes.setdefault(cls, {"documents": 0, "with_rows": 0, "no_rows": 0, "stamps": {},
                                     "cuts": [], "passages": 0, "pairs": 0, "passages_in_no_pair": 0,
                                     "at_limit": 0, "largest_limit": None, "no_coverage": 0})
        c["documents"] += 1
        if rows is None:
            c["no_rows"] += 1
            continue
        c["with_rows"] += 1
        split, coverage = counts["split"], counts["coverage"]
        if split is None:
            raise Refused("a document's pair rows carry no split stamp (made under the old split)")
        else:
            stamp = json.dumps({k: v for k, v in split.items() if k != "no_space_cuts"}, sort_keys=True)
            c["stamps"][stamp] = c["stamps"].get(stamp, 0) + 1
            c["cuts"].append(int(split.get("no_space_cuts") or 0))
        if coverage is None:
            c["no_coverage"] += 1
        else:
            c["passages"] += int(coverage.get("passages") or 0)
            c["pairs"] += int(coverage.get("pairs") or 0)
            c["passages_in_no_pair"] += int(coverage.get("passages_in_no_pair") or 0)
            limit = coverage.get("limit")
            c["at_limit"] += bool(limit) and coverage.get("pairs") == limit
            c["largest_limit"] = max(c["largest_limit"] or 0, int(limit or 0))
    out = {}
    for cls, c in sorted(classes.items()):
        cuts = c.pop("cuts")
        out[cls] = dict(c, no_space_cuts={"sum": sum(cuts), "median": statistics.median(cuts) if cuts else None,
                                          "documents_with_one_or_more": sum(1 for n in cuts if n > 0),
                                          "documents_counted": len(cuts)})
    return out


def run(runs, classes_path, out, split=None):
    out = Path(out)
    if out.exists():
        raise Refused("the report file exists: it is written once")
    expected = expected_split(split)
    try:
        classes = json.loads(Path(classes_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Refused("the class file cannot be read")
    if not isinstance(classes, dict) or not classes or not all(isinstance(k, str) and isinstance(v, str) and v
                                                               for k, v in classes.items()):
        raise Refused("the class file is not a non-empty {document id: class} object")
    runs = Path(runs)
    per_document = []
    for document_id, cls in sorted(classes.items()):
        folder = runs / document_id
        if not folder.is_dir():
            raise Refused("a document of the class file has no run folder")
        rows = document_rows(folder, document_id)
        counts = document_counts(rows) if rows is not None else None
        if counts is not None:
            check_split(counts["split"], expected)
        per_document.append((cls, rows, counts))
    report = {"schema": SCHEMA, "rule": "CONTRADOC_NEWSHIMMER_PREREG section 5; counts only, never a signal",
              "split": expected, "documents": len(per_document), "by_class": summarise(per_document)}
    with open(out, "x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


def lines(report):
    out = ["cd_split_counts: %d documents" % report["documents"]]
    for cls, c in report["by_class"].items():
        cuts = c["no_space_cuts"]
        out.append("class %s: documents %d, with pair rows %d, no pair rows %d; no-space cuts sum %d, "
                   "median %s, documents with one or more %d; passages %d, pairs %d, passages in no pair %d, "
                   "documents at their limit %d, largest limit %s" % (
                       cls, c["documents"], c["with_rows"], c["no_rows"], cuts["sum"], cuts["median"],
                       cuts["documents_with_one_or_more"], c["passages"], c["pairs"], c["passages_in_no_pair"],
                       c["at_limit"], c["largest_limit"]))
    return out


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", required=True)
    parser.add_argument("--classes", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--split", default=None,
                        help="the split the run was made under, as JSON {rule, no_space_min_letters}; "
                             "default passage_pairs.split_stamp() of the shipped config")
    args = parser.parse_args(argv)
    try:
        report = run(args.runs, args.classes, args.out, args.split)
    except Refused as exc:
        print("cd_split_counts stopped: %s" % exc, file=sys.stderr)
        return 3
    for line in lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
