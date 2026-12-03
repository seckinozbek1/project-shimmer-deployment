"""Corr2Cause adapter (Annex D, D-S78): the causal-readiness probe's second set, measurement only.

Never trained, tuned or calibrated on (D-S78 item 1, D-S71 item 1); the train split is never an
input. The probe's plan is docs/loop/stages/CAUSAL_PROBE_PLAN.md (lane/causal); the success rule
is docs/loop/stages/targets/OTHER_DOMAIN_RULES.md. Every item is on the holdout side.

The release file is the test split of the default (unperturbed) set inside the authors' Edmond
record (doi:10.17617/3.VYGWHY, `corr2cause_supplementary.zip`, CC0 1.0; lane causal, D-362: the
Hugging Face copy states no licence); 1,162 rows in the paper. Its columns are expected to be the
Hugging Face copy's, read there from the dataset's schema and confirmed on the first rows of the
TRAIN split only (no test row read here): `input`, `label` (1 valid, 0 invalid), `num_variables`
and `template`; a file without them is refused and role B stops. `input` writes the premise after `Premise: ` and the hypothesis after
`Hypothesis: `, each once (confirmed on those train rows); a row where either marker is not
there exactly once is refused, never guessed. The item id is the zero-based row number among
the file's data rows, as a decimal string (the plan's rule).

One document per item: the premise, one part. One rule per item: the hypothesis. CLEAR = valid,
FLAG = invalid. `template` is the relation class (the plan's six classes, its Section 2.2;
the release names them parent, child, non-parent ancestor, non-child descendant,
has_confounder, has_collider) and rides in the answer key only. A label that is not valid
(invalid, undecided, a refusal, ABSTAIN) is read as a prediction of invalid: it can lower
recall and never raise precision (the plan's Section 5).

Usage: as the CLadder adapter.
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from common import bundle, compare, ids, mapping, metrics  # noqa: E402

BENCHMARK = "corr2cause"
RULE_NAME = "Hypothesis"
RULE_TEMPLATE = ("Hypothesis: {hypothesis} The hypothesis is met only when the statistical "
                 "relations the document states imply it, assuming they are all the relations "
                 "among its variables.")

# --- source schema (dataset schema; the markers confirmed on train rows) -----------------
TEXT_FIELD = "input"
LABEL_FIELD = "label"
VARIABLES_FIELD = "num_variables"
CLASS_FIELD = "template"
ROW_FIELD = "__row__"              # the adapter's own note: the row number, never a source field
PREMISE_MARK = "Premise:"
HYPOTHESIS_MARK = "Hypothesis:"
GOLD_VALUES = {"1": "valid", "0": "invalid"}
# No field of the release is text that must stay out: `template` (the class) and `num_variables`
# ride in the answer key only, and are short words or numbers the premise may itself write.
NEVER_IN_A_BUNDLE = ()
# ------------------------------------------------------------------------------------------

CLASS_ORDER = ("parent", "child", "non-parent ancestor", "non-child descendant",
               "has_confounder", "has_collider")
PER_CLASS = 50
SEED = "20261108"

BUILD_OPTIONS = (("--sample", "the sample file `draw` wrote: only its ids are built"),)
STRATA = ("relation",)
REWEIGHT_BY, REWEIGHT_WITHIN = "relation", None
FIELDS_ARM_DECLARED = True
BOOTSTRAP_NAME = "F1 of valid, any other label read as invalid"
BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_SEED = SEED
# D-376: the primary comparison is the paired-bootstrap interval on the difference of F1 of
# valid (`compare`'s `primary`); the exact McNemar test stays, labelled secondary.

SPEC = mapping.Spec(
    BENCHMARK,
    labels={mapping.FLAG: "invalid", mapping.CLEAR: "valid", mapping.UNDECIDED: None},
    b1_labels={"valid": mapping.CLEAR, "invalid": mapping.FLAG, "undecided": mapping.UNDECIDED},
    s2=False)


def read_source(path) -> list:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    rows = (list(csv.DictReader(io.StringIO(text)))
            if path.suffix.lower() == ".csv" else json.loads(text))
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("expected a list of rows")
    out = []
    for k, r in enumerate(rows):
        missing = [f for f in (TEXT_FIELD, LABEL_FIELD, CLASS_FIELD) if f not in r]
        if missing:
            raise ValueError("a row lacks " + ", ".join(missing))
        if ROW_FIELD in r:
            raise ValueError("a row carries the adapter's own key " + ROW_FIELD)
        out.append(dict(r, **{ROW_FIELD: str(k)}))
    return out


def _id(record) -> str:
    return record[ROW_FIELD]


def split_input(text: str) -> tuple:
    """(premise, hypothesis): the text after each marker, each marker exactly once, the
    premise's before the hypothesis's; whitespace at the ends dropped."""
    text = str(text)
    if text.count(PREMISE_MARK) != 1 or text.count(HYPOTHESIS_MARK) != 1:
        raise ValueError("the input does not hold each marker exactly once")
    p, h = text.index(PREMISE_MARK), text.index(HYPOTHESIS_MARK)
    if not p < h or text[:p].strip():
        raise ValueError("the input is not a premise followed by a hypothesis")
    return text[p + len(PREMISE_MARK):h].strip(), text[h + len(HYPOTHESIS_MARK):].strip()


def _gold(record) -> str:
    value = str(record[LABEL_FIELD]).strip()
    if value not in GOLD_VALUES:
        raise ValueError("unrecognised %s value %r in row %s" % (LABEL_FIELD, value, _id(record)))
    return GOLD_VALUES[value]


def relation(record) -> str:
    value = str(record[CLASS_FIELD]).strip()
    if value not in CLASS_ORDER:
        raise ValueError("unrecognised %s value %r in row %s" % (CLASS_FIELD, value, _id(record)))
    return value


def document_key(record) -> str:
    """The source document id a record's document is built under (the exclusion key)."""
    return _id(record)


def documents(records, options=None) -> list:
    options = options or {}
    records = compare.keep_sampled(records, options.get("sample"), _id)
    out = []
    for r in records:
        sid = _id(r)
        premise, hypothesis = split_input(r[TEXT_FIELD])
        item_id = ids.opaque_item_id(BENCHMARK, sid)
        rid = bundle.RULE_ID_PREFIX + item_id
        out.append({
            "document_id": ids.opaque_document_id(BENCHMARK, sid), "source_document_id": sid,
            "split_key": sid, "cluster": sid, "side": ids.HOLDOUT,
            "parts": [{"text": premise, "words": ids.word_count(premise), "source": {"part": "premise"}}],
            "rules": [{"rule_id": rid, "name": RULE_NAME,
                       "text": RULE_TEMPLATE.format(hypothesis=bundle.one_space(hypothesis))}],
            "items": [{"item_id": item_id, "source_item_id": sid, "rule_id": rid,
                       "gold": _gold(r), "location_measurable": False,
                       "extra": {"relation": relation(r),
                                 "num_variables": str(r.get(VARIABLES_FIELD, "")).strip()}}],
            "record_extra": {"side_rule": "probe: every item holdout, no development part (D-S78)"}})
    return out


def split_rows(records, _args=None) -> list:
    return sorted(({"source_document_id": _id(r), "split_key": _id(r), "side": ids.HOLDOUT}
                   for r in records), key=lambda r: int(r["source_document_id"]))


def draw_plan(records, _side=None) -> dict:
    """The plan's draw (sections 2.2, 2.4): 50 per relation class from the test split, the
    class's own valid and invalid mix left as it is; per class the row numbers sorted as
    strings, sampled by random.Random('20261108:<class>'), sorted. A class with fewer than 50
    rows gives all of them. A row whose class is not one of the six is refused at reading."""
    by_class, counts = {}, {}
    for r in records:
        key = relation(r)
        split_input(r[TEXT_FIELD])     # a row that cannot be read is refused before any draw
        by_class.setdefault(key, []).append(_id(r))
        counts[key] = counts.get(key, 0) + 1
    quota = {c: min(PER_CLASS, len(by_class.get(c, ()))) for c in CLASS_ORDER}
    drawn = compare.draw_ids(by_class, quota, SEED)
    return {"benchmark": BENCHMARK, "seed": SEED, "rule": "CAUSAL_PROBE_PLAN.md sections 2.2 and 2.4",
            "quota": quota, "drawn": {k: len(v) for k, v in drawn.items()},
            "ids": sorted((i for v in drawn.values() for i in v), key=int),
            "population": {"counts": dict(sorted(counts.items()))}}


def item_correct(label, gold) -> bool:
    """A label that is not valid is a prediction of invalid."""
    return (label == "valid") == (gold == "valid")


def _as_binary(pairs):
    return [("valid" if p == "valid" else "invalid", g) for p, g in pairs]


def bootstrap_measure(pairs) -> float:
    return metrics.class_scores(_as_binary(pairs), "valid")["f1"]


def headline(pairs, rows, answers, unit_text=None) -> dict:
    """F1 of the valid class (the paper's primary measure), precision, recall and accuracy,
    any label that is not valid read as invalid; overall and by relation class as drawn."""
    def block(sub):
        binary = _as_binary(sub)
        scores = metrics.class_scores(binary, "valid")
        return {"f1": scores["f1"], "precision": scores["precision"], "recall": scores["recall"],
                "accuracy": metrics.accuracy(binary)["accuracy"], "n": len(sub),
                "zero_denominators": scores["zero_denominators"]}
    classes = sorted({answers[r["item_id"]]["relation"] for r in rows})
    overall = block(pairs)
    return {"headline_measure": "F1 of valid, any other label read as invalid",
            "headline_value": overall["f1"], "valid": overall,
            "abstain_read_as_invalid": sum(1 for p, _g in pairs if p == mapping.ABSTAIN),
            "by_relation": {c: block([(p, g) for (p, g), r in zip(pairs, rows)
                                      if answers[r["item_id"]]["relation"] == c]) for c in classes}}


if __name__ == "__main__":
    sys.exit(compare.main(sys.modules[__name__]))
