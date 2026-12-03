"""PUBHEALTH in the paper's own four labels (Annex D, D-S77; D-376): for the arms that can write them.

The same claims, articles, parts, sample and exclusions as `pubhealth/adapter.py`, whose reading
this module imports and does not repeat; only the rule, the B1 entry (`pubhealth_four` in
b1_prompt.json) and the gold differ. The gold is the release's own label: true, false, mixture or
unproven. Shimmer's pipeline (B3) decides three classes, so it is scored by `pubhealth` alone
(three classes, mixture read as refutes, "not the paper's setting"); this adapter serves B1 and
the cloud reference, whose replies name a label.

Commands: `build`, `split`, `bands`, `draw` and `overlap` as `pubhealth`'s (a build from the same
`--sample` holds the same claims under this adapter's own opaque ids). `label` and `score` are
refused: a four-label reply has no place in the three-class mapping. `score-four --items <items.json>
--runs <folder> --bundles <build> --out <file> [--population <draw file>]` reads one bare_model.py
output folder per document (`<runs>/<document id>/labels/<item id>.json`), takes each reply's label
by the section 5.4 parser's normalisation, and writes four-class macro-F1 (ABSTAIN, for a missing,
failed or unknown label, matches no class), accuracy, the confusion matrix and, with the draw's
file, macro-F1 reweighted to the test split's own label mix.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from common import bundle, compare, mapping, metrics  # noqa: E402

_spec = importlib.util.spec_from_file_location("pubhealth_three", HERE.parent / "pubhealth" / "adapter.py")
three = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(three)

BENCHMARK = "pubhealth_four"
RULE_NAME = "Claim"
RULE_TEMPLATE = ("Claim examined by this article: {claim} Decide from the article whether the claim "
                 "is true, false, a mixture (true only in part), or unproven (the article does not "
                 "settle it).")
CLASSES = ("true", "false", "mixture", "unproven")
COMPARABILITY_NOTE = ("the paper's four labels; a sample of the test split, not all of it, and the "
                      "article text rather than the paper's selected sentences or a summary")

NEVER_IN_A_BUNDLE = three.NEVER_IN_A_BUNDLE
BUILD_OPTIONS = three.BUILD_OPTIONS
STRATA = three.STRATA
REWEIGHT_BY, REWEIGHT_WITHIN = three.REWEIGHT_BY, None
read_source = three.read_source
document_key = three.document_key
split_rows = three.split_rows
draw_plan = three.draw_plan

# cli.build reads no SPEC; this one exists for the refusal of the three-class commands only
SPEC = mapping.Spec(BENCHMARK, labels={mapping.FLAG: "false", mapping.CLEAR: "true",
                                       mapping.UNDECIDED: "unproven"},
                    b1_labels={}, s2=False)


def documents(records, options=None) -> list:
    """`pubhealth`'s documents with this adapter's ids, rule and four-label gold."""
    from common import ids
    out = []
    for doc in three.documents(records, options):
        rules, items = [], []
        claims = {three._claim(r): r for r in records}
        for item in doc["items"]:
            sid = item["source_item_id"]
            item_id = ids.opaque_item_id(BENCHMARK, sid)
            rid = bundle.RULE_ID_PREFIX + item_id
            rules.append({"rule_id": rid, "name": RULE_NAME, "text": RULE_TEMPLATE.format(
                claim=bundle.one_space(str(claims[ids.key_string(sid)][three.CLAIM_FIELD])))})
            label = item["extra"]["source_label"]
            items.append(dict(item, item_id=item_id, rule_id=rid, gold=label))
        out.append(dict(doc, document_id=ids.opaque_document_id(BENCHMARK, doc["source_document_id"]),
                        rules=rules, items=items))
    return out


def label_of(record):
    if not isinstance(record, dict) or record.get("abstain") or not record.get("label"):
        return mapping.ABSTAIN
    name = mapping.normalise_b1_label(record["label"])
    return name if name in CLASSES else mapping.ABSTAIN


def score_four(items_path, runs_root, bundles, population=None) -> dict:
    items = mapping.read_items(items_path)
    foreign = sorted({str(i.get("benchmark")) for i in items} - {BENCHMARK})
    if foreign:
        raise ValueError("items of another benchmark: " + ", ".join(foreign))
    answers, _docs = metrics.read_gold(bundles)
    triples, unread = [], 0
    for item in sorted(items, key=lambda i: i["item_id"]):
        path = Path(runs_root) / item["document_id"] / mapping.B1_LABELS_DIR / (item["item_id"] + ".json")
        record = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
        predicted = label_of(record)
        unread += predicted == mapping.ABSTAIN
        gold = answers[item["item_id"]]["gold"]
        triples.append((predicted, gold, gold))
    pairs = [(p, g) for p, g, _s in triples]
    result = metrics.macro_f1(pairs, CLASSES)
    out = {"benchmark": BENCHMARK, "comparability_note": COMPARABILITY_NOTE,
           "measure": "macro-F1 over true, false, mixture, unproven", "macro_f1": result["macro_f1"],
           "per_class": result["per_class"], "accuracy": metrics.accuracy(pairs),
           "abstain": unread, "items": len(pairs), "confusion": metrics.confusion(pairs, CLASSES)}
    if population is not None:
        out["reweighted_macro_f1"] = compare.weighted_macro_f1(triples, population["counts"], CLASSES)
    return out


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("label", "score"):
        print("refused: %s takes four labels; use score-four (B3 is scored by the pubhealth adapter)"
              % argv[0], file=sys.stderr)
        return compare.EXIT_REFUSED
    if not argv or argv[0] != "score-four":
        return compare.main(sys.modules[__name__], argv)
    parser = argparse.ArgumentParser(prog=BENCHMARK + " score-four")
    for name in ("--items", "--runs", "--bundles", "--out"):
        parser.add_argument(name, required=True)
    parser.add_argument("--population")
    args = parser.parse_args(argv[1:])
    try:
        population = None
        if args.population:
            data = json.loads(Path(args.population).read_text(encoding="utf-8"))
            population = data.get("population", data)
        result = score_four(args.items, args.runs, args.bundles, population)
    except (ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc, file=sys.stderr)
        return compare.EXIT_REFUSED
    bundle.write_json(Path(args.out), result)
    print(json.dumps({"macro_f1": result["macro_f1"], "items": result["items"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
