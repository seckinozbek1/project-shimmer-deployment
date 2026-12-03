"""PUBHEALTH adapter (Annex D, D-S77 and D-S85): a claim checked against the article that examines it.

Development and out-of-domain check only, outside the preregistration (D-S77 item 2: the sealed
part enters the sealed evaluation only by an open amendment of the preregistration, before any
sealed material is opened). The written rule, the label mapping and the comparison are in
docs/loop/stages/targets/OTHER_DOMAIN_RULES.md, written before any test item was read.

One document per distinct article text (`main_text`): claims that share an article are items
of one document, so they fall on one side. The split key is the article text's SHA-256
(`ids.text_identity`), so the side never depends on a claim id. The document is the article
text alone: `explanation` (the fact-checker's own justification of the verdict), `sources`,
`fact_checkers`, `subjects` and `date_published` never reach a bundle. The article is split
into parts of whole sentences (the section 1 sentence rule's boundaries), a part closing before
the sentence that would take it past PART_WORDS words; a single longer sentence is a part of
its own. Measured on 100 rows of the train split (no test or validation row read): no article
text holds a line break, so blank-line paragraphs would give one part per document.

Gold, mapped by the rule written before any read: true -> supports, false -> refutes,
mixture -> refutes (the claim as written is not borne out: true only in part), unproven ->
not enough info. The release's own label is kept beside the gold (`source_label`) and every
score reports it apart, with the measures that leave mixture out.

Written on hand-written synthetic items (fixtures/synthetic_items.json); the field names and
label values were read from the dataset card's schema (`bigbio/pubhealth`, config
`pubhealth_source`) and confirmed on 100 rows of its train split (structure only).

Usage: as the ContraDoc adapter (build, split, bands, label, score), plus `draw`, `compare`
and `report` (common/compare.py): the seeded draw, the paired exact McNemar test against B1
and the per-label figures. Build option `--sample <file>`, the claims `draw` chose.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from common import bundle, compare, detection, ids, mapping, metrics  # noqa: E402

BENCHMARK = "pubhealth"
RULE_NAME = "Claim"
RULE_TEMPLATE = ("Claim examined by this article: {claim} The claim is met only when the article "
                 "shows it to be true as stated; a claim the article shows to be false, or true "
                 "only in part, is not met. If the article does not settle the claim, emit "
                 "UNCERTAIN.")
PART_WORDS = 200

# --- source schema --------------------------------------------------------------------
# Read from the card's schema (datasets-server info, bigbio/pubhealth, pubhealth_source) and
# confirmed on 100 train rows (structure only, D-S77 lane, 9 November 2026).
ID_FIELD = "claim_id"          # confirmed: a string
CLAIM_FIELD = "claim"          # confirmed: a string
TEXT_FIELD = "main_text"       # confirmed: a string with no line break in 100 of 100 rows
LABEL_FIELD = "label"          # confirmed: the card's ClassLabel, an integer in the parquet form
# The ClassLabel names in index order, as the card's schema gives them; the original TSV
# release writes the names themselves. Either form is read; anything else is refused.
LABEL_NAMES = ("true", "false", "unproven", "mixture")
NEVER_IN_A_BUNDLE = ("explanation", "sources", "fact_checkers", "subjects", "date_published")
# ---------------------------------------------------------------------------------------

GOLD_OF = {"true": "supports", "false": "refutes", "mixture": "refutes",
           "unproven": "not enough info"}
CLASSES = ("supports", "refutes", "not enough info")

# The draw (OTHER_DOMAIN_RULES.md, written before any read): from the release's test split,
# per side by the hash rule on the article key, per source label, the claim ids sorted as
# strings, sampled by random.Random('<SEED>:<side>:<label>'), sorted. A label with fewer
# claims on that side than its quota gives all of them; nothing is topped up.
DRAW_QUOTA = {"development": 15, "holdout": 75}
DRAW_ORDER = ("true", "false", "mixture", "unproven")
SEED = "20261109:pubhealth"
BUILD_OPTIONS = (("--sample", "the sample file `draw` wrote: only its claims are built"),)
STRATA = ("source_label",)
REWEIGHT_BY, REWEIGHT_WITHIN = "source_label", None
WEIGHTED_CLASSES = ("supports", "refutes", "not enough info")
COMPARABILITY_NOTE = ("not the paper's setting: three classes, mixture read as refutes, against the "
                      "paper's four (D-376); the four-class figure is pubhealth_four's")

SPEC = mapping.Spec(
    BENCHMARK,
    labels={mapping.FLAG: "refutes", mapping.CLEAR: "supports",
            mapping.UNDECIDED: "not enough info"},
    b1_labels={"refutes": mapping.FLAG, "supports": mapping.CLEAR,
               "not enough info": mapping.UNDECIDED},
    s2=False,
    detection=detection.THREE_WAY)   # read as SciTab's in detection_dev


def read_source(path) -> list:
    """A JSON list of records (or JSON lines), or a tab-separated file whose header row names
    the fields, as the release writes them."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".tsv":
        rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    elif path.suffix.lower() == ".jsonl":
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        rows = json.loads(text)
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("expected a list of claim records")
    for r in rows:
        missing = [f for f in (ID_FIELD, CLAIM_FIELD, TEXT_FIELD, LABEL_FIELD) if f not in r]
        if missing:
            raise ValueError("a record lacks " + ", ".join(missing))
    return rows


def source_label(record) -> str:
    """The release's own label name: a name as written, or a ClassLabel index read by the
    card's name order. Anything else is refused, never guessed."""
    value = record.get(LABEL_FIELD)
    if isinstance(value, bool):
        raise ValueError("a boolean label for claim %s" % record.get(ID_FIELD))
    if isinstance(value, int) and 0 <= value < len(LABEL_NAMES):
        return LABEL_NAMES[value]
    if isinstance(value, str) and value.strip().lower() in GOLD_OF:
        return value.strip().lower()
    raise ValueError("unrecognised %s value %r for claim %s" % (LABEL_FIELD, value, record.get(ID_FIELD)))


_SENTENCE_GAP = re.compile(r"(?<=[.!?])\s+")


def part_spans(text: str) -> list:
    """[(start, end)] of the parts: whole sentences, each part closing before the sentence that
    would take it past PART_WORDS words; a longer sentence stands alone. Leading and trailing
    whitespace of a part is outside its span."""
    sentences, pos = [], 0
    for gap in _SENTENCE_GAP.finditer(text):
        sentences.append((pos, gap.start()))
        pos = gap.end()
    sentences.append((pos, len(text)))
    spans, start, end, words = [], None, None, 0
    for s, e in sentences:
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if s >= e:
            continue
        n = ids.word_count(text[s:e])
        if start is not None and words + n > PART_WORDS:
            spans.append((start, end))
            start = None
        if start is None:
            start, words = s, 0
        end, words = e, words + n
    if start is not None:
        spans.append((start, end))
    return spans


def _articles(records) -> dict:
    """{article key: its claims in file order}; the key is the article text's SHA-256."""
    out = {}
    for r in records:
        out.setdefault(ids.text_identity(str(r[TEXT_FIELD])), []).append(r)
    return out


def _claim(record) -> str:
    return ids.key_string(record[ID_FIELD])


def document_key(record) -> str:
    """The source document id a record's document is built under (the exclusion key)."""
    return ids.text_identity(str(record[TEXT_FIELD]))


def documents(records, options=None) -> list:
    options = options or {}
    records = compare.keep_sampled(records, options.get("sample"), _claim)
    claim_ids = [ids.key_string(r[ID_FIELD]) for r in records]
    if len(set(claim_ids)) != len(claim_ids):
        raise ValueError("duplicate claim id")
    out = []
    for key, claims in sorted(_articles(records).items()):
        text = str(claims[0][TEXT_FIELD])
        rules, items = [], []
        for claim in claims:
            label = source_label(claim)
            item_id = ids.opaque_item_id(BENCHMARK, claim[ID_FIELD])
            rid = bundle.RULE_ID_PREFIX + item_id
            rules.append({"rule_id": rid, "name": RULE_NAME,
                          "text": RULE_TEMPLATE.format(claim=bundle.one_space(str(claim[CLAIM_FIELD])))})
            items.append({"item_id": item_id, "source_item_id": claim[ID_FIELD], "rule_id": rid,
                          "gold": GOLD_OF[label], "location_measurable": False,
                          "extra": {"source_label": label}})
        out.append({
            "document_id": ids.opaque_document_id(BENCHMARK, key),
            "source_document_id": key, "split_key": key, "cluster": key,
            "side": ids.split_side(key),
            "parts": [{"text": text[s:e], "words": ids.word_count(text[s:e]),
                       "source": {"start": s, "end": e}} for s, e in part_spans(text)],
            "rules": rules, "items": items,
            "record_extra": {"claims": len(claims)}})
    return out


def split_rows(records, _args=None) -> list:
    rows = [{"source_document_id": key, "split_key": key, "side": ids.split_side(key),
             "source_item_ids": sorted(ids.key_string(c[ID_FIELD]) for c in claims)}
            for key, claims in _articles(records).items()]
    return sorted(rows, key=lambda r: r["source_document_id"])


def draw_plan(records, side=None) -> dict:
    if side not in DRAW_QUOTA:
        raise ValueError("the PUBHEALTH draw needs --side development|holdout")
    by_label, counts, split_counts = {}, {}, {}
    for key, claims in _articles(records).items():
        for c in claims:
            label = source_label(c)
            split_counts[label] = split_counts.get(label, 0) + 1
            if ids.split_side(key) != side:
                continue
            by_label.setdefault(label, []).append(_claim(c))
            counts[label] = counts.get(label, 0) + 1
    quota = {k: min(DRAW_QUOTA[side], len(by_label.get(k, ()))) for k in DRAW_ORDER}
    drawn = compare.draw_ids(by_label, quota, SEED + ":" + side)
    return {"benchmark": BENCHMARK, "side": side, "seed": SEED + ":" + side,
            "rule": "docs/loop/stages/targets/OTHER_DOMAIN_RULES.md, PUBHEALTH, the draw",
            "quota": quota, "drawn": {k: len(v) for k, v in drawn.items()},
            "ids": sorted(i for v in drawn.values() for i in v),
            # the figures are reweighted to the test split's own label mix (D-376)
            "population": {"counts": dict(sorted(split_counts.items())), "of": "the input, after exclusion"},
            "side_counts": dict(sorted(counts.items()))}


def _view(pairs, rows, answers, keep):
    return [(p, g) for (p, g), r in zip(pairs, rows) if keep(answers[r["item_id"]]["source_label"])]


def headline(pairs, rows, answers=None, unit_text=None) -> dict:
    """Macro-F1 over supports, refutes and not enough info (ABSTAIN a predicted column that
    matches no gold), the confusion matrix, the release's four labels apart, macro-F1 with
    mixture left out, and accuracy on the true and false claims alone."""
    result = metrics.macro_f1(pairs, CLASSES)
    by_source = {}
    for (p, _g), r in zip(pairs, rows):
        name = answers[r["item_id"]]["source_label"]
        cell = by_source.setdefault(name, {c: 0 for c in CLASSES + (mapping.ABSTAIN,)})
        cell[p if p in cell else mapping.ABSTAIN] += 1
    without_mixture = metrics.macro_f1(_view(pairs, rows, answers, lambda s: s != "mixture"), CLASSES)
    true_false = metrics.accuracy(_view(pairs, rows, answers, lambda s: s in ("true", "false")))
    return {"comparability_note": COMPARABILITY_NOTE,
            "headline_measure": "macro-F1 over supports, refutes, not enough info (mixture read as refutes)",
            "headline_value": result["macro_f1"],
            "measure": "macro-F1 over supports, refutes, not enough info",
            "macro_f1": result["macro_f1"], "per_class": result["per_class"],
            "zero_denominators": result["zero_denominators"],
            "confusion": metrics.confusion(pairs, CLASSES),
            "by_source_label": {k: by_source[k] for k in sorted(by_source)},
            "macro_f1_without_mixture": without_mixture["macro_f1"],
            "accuracy_true_and_false_only": true_false,
            "accuracy": metrics.accuracy(pairs)}


if __name__ == "__main__":
    sys.exit(compare.main(sys.modules[__name__]))
