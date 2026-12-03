"""CLadder adapter (Annex D, D-S78): the causal-readiness probe's first set, measurement only.

Never trained, tuned or calibrated on (D-S78 item 1, D-S71 item 1). The probe's plan is
docs/loop/stages/CAUSAL_PROBE_PLAN.md (lane/causal); its sizes, strata, seed and B1 wording are
read from there, and the success rule is docs/loop/stages/targets/OTHER_DOMAIN_RULES.md. Every
item is on the holdout side: the probe has no development part, and nothing is built from a
read of its items.

One document per question: the release's given information and its question, joined by one
line feed (two declared fields joined without reading either), one part. One rule per item.
CLEAR = yes, FLAG = no; the probe has no undecided gold, so an undecided answer is ABSTAIN,
counted wrong (the paper's accuracy has no abstention). `reasoning`, `desc_id`, `graph_id`,
`story_id`, the model id and `groundtruth` never reach a bundle. The rung and query type ride in the answer key only, for
the per-rung and per-type figures.

Two arms on the same items: B1 through bare_model.py (the `cladder` entry of b1_prompt.json,
worded as the plan fixes it), and the fields arm (`label-fields`, common/compare.py), whose
answers the causal engine computes from fields a model filled.

The release file is `cladder-v1-balanced.json` inside `data/cladder-v1.zip` of the MIT
repository github.com/causalNLP/cladder (lane causal, D-362: no statement of a licence was found
for the Hugging Face copy or for v1.5's data). Its fields are the repository README's:
`question_id`, `given_info`, `question`, `answer`, `reasoning`, `desc_id`, and `meta` holding
`query_type`, `rung`, `story_id`, `graph_id`, `model_id` and `groundtruth`. `read_source` lifts
`meta`'s fields into the record (a name in both is refused) and refuses a record without the
declared ones. No row was opened here, so role B reports the field names (names only) before
any build.

Usage: as the ContraDoc adapter (build, split, bands, label, score), plus `draw`,
`label-fields`, `compare` and `report` (common/compare.py). Build options: `--sample <file>`,
the ids `draw` chose.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from common import bundle, compare, ids, mapping, metrics  # noqa: E402

BENCHMARK = "cladder"
RULE_ID = "CONV-CLAD-01"
RULE_NAME = "Answer"
RULE_TEXT = ("The answer to the question at the end of the document is yes, computed from the "
             "numbers and the causal relations the document states.")

# --- source schema (the repository README's fields for v1) -------------------------------
ID_FIELD = "question_id"
TEXT_FIELDS = ("given_info", "question")   # joined by one line feed, in this order
LABEL_FIELD = "answer"             # yes or no
META_FIELD = "meta"                # lifted into the record by read_source
RUNG_FIELD = "rung"                # 1, 2 or 3, under meta
QUERY_FIELD = "query_type"         # under meta
NEVER_IN_A_BUNDLE = ("reasoning", "desc_id", "graph_id", "story_id", "model_id", "groundtruth")
GOLD_VALUES = {"yes": "yes", "no": "no"}
# ------------------------------------------------------------------------------------------

# The plan's strata (CAUSAL_PROBE_PLAN.md section 2.1): per rung, its query types in this order.
RUNG_TYPES = {"1": ("correlation", "marginal", "exp_away"),
              "2": ("ate", "backadj", "collider_bias"),
              "3": ("ett", "nde", "nie", "det-counterfactual")}
PER_RUNG = 144   # the plan's exact McNemar power (the lead's ruling 5, D-360)
SEED = "20261108"

BUILD_OPTIONS = (("--sample", "the sample file `draw` wrote: only its ids are built"),)
STRATA = ("rung", "query_type")
REWEIGHT_BY, REWEIGHT_WITHIN = "query_type", "rung"
REWEIGHT_OUTER = True     # overall accuracy also reweighted to the rung mix (D-376)
COMPARABILITY_NOTE = "close: v1 balanced file, not v1.0 aggregate"     # D-376, on every row
FIELDS_ARM_DECLARED = True

SPEC = mapping.Spec(
    BENCHMARK,
    labels={mapping.FLAG: "no", mapping.CLEAR: "yes", mapping.UNDECIDED: None},
    b1_labels={"yes": mapping.CLEAR, "no": mapping.FLAG, "undecided": mapping.UNDECIDED},
    s2=False)   # no detection_dev reading is declared: the probe is scored once, as planned
CLASSES = ("yes", "no")


def read_source(path) -> list:
    """The release JSON: a list of question records, each `meta`'s fields lifted into the
    record. A record without the declared fields, or with a `meta` field the record also holds,
    is refused, naming them."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("expected a list of question records")
    out = []
    for r in rows:
        meta = r.get(META_FIELD)
        if not isinstance(meta, dict):
            raise ValueError("a record lacks the declared column(s) " + META_FIELD)
        both = sorted(set(meta) & (set(r) - {META_FIELD}))
        if both:
            raise ValueError("a record holds %s both in meta and outside it" % ", ".join(both))
        flat = dict({k: v for k, v in r.items() if k != META_FIELD}, **meta)
        missing = [f for f in (ID_FIELD, LABEL_FIELD, RUNG_FIELD, QUERY_FIELD) + TEXT_FIELDS if f not in flat]
        if missing:
            raise ValueError("a record lacks the declared column(s) " + ", ".join(missing))
        out.append(flat)
    return out


def question_text(record) -> str:
    """The given information and the question, each stripped, joined by one line feed."""
    return "\n".join(str(record[f]).replace("\r\n", "\n").strip() for f in TEXT_FIELDS)


def _id(record) -> str:
    return ids.key_string(str(record[ID_FIELD]).strip())


def _rung(record) -> str:
    value = str(record[RUNG_FIELD]).strip()
    if value not in RUNG_TYPES:
        raise ValueError("unrecognised rung %r for question %s" % (value, _id(record)))
    return value


def _gold(record) -> str:
    value = str(record[LABEL_FIELD]).strip().lower()
    if value not in GOLD_VALUES:
        raise ValueError("unrecognised %s value %r for question %s" % (LABEL_FIELD, value, _id(record)))
    return GOLD_VALUES[value]


def stratum(record) -> str:
    return _rung(record) + ":" + str(record[QUERY_FIELD]).strip()


def document_key(record) -> str:
    """The source document id a record's document is built under (the exclusion key)."""
    return _id(record)


def documents(records, options=None) -> list:
    options = options or {}
    records = compare.keep_sampled(records, options.get("sample"), _id)
    seen, out = set(), []
    for r in records:
        sid = _id(r)
        if sid in seen:
            raise ValueError("duplicate question id " + sid)
        seen.add(sid)
        text = question_text(r)
        item_id = ids.opaque_item_id(BENCHMARK, sid)
        out.append({
            "document_id": ids.opaque_document_id(BENCHMARK, sid), "source_document_id": sid,
            "split_key": sid, "cluster": sid, "side": ids.HOLDOUT,
            "parts": [{"text": text, "words": ids.word_count(text), "source": {"part": "question"}}],
            "rules": [{"rule_id": RULE_ID, "name": RULE_NAME, "text": RULE_TEXT}],
            "items": [{"item_id": item_id, "source_item_id": sid, "rule_id": RULE_ID,
                       "gold": _gold(r), "location_measurable": False,
                       "extra": {"rung": _rung(r), "query_type": str(r[QUERY_FIELD]).strip()}}],
            "record_extra": {"side_rule": "probe: every item holdout, no development part (D-S78)"}})
    return out


def split_rows(records, _args=None) -> list:
    return sorted(({"source_document_id": _id(r), "split_key": _id(r), "side": ids.HOLDOUT}
                   for r in records), key=lambda r: r["source_document_id"])


def draw_plan(records, _side=None) -> dict:
    """The plan's draw (section 2.1, 2.4): 144 per rung spread over its query types by
    `compare.allocate`; per stratum `<rung>:<query type>` the ids sorted as strings, sampled
    by random.Random('20261108:<stratum>'), sorted. A query type the plan does not list is
    drawn from never and counted. The population counts are written for the reweighted figures."""
    by_stratum, counts, unlisted = {}, {}, {}
    for r in records:
        key = stratum(r)
        counts[key] = counts.get(key, 0) + 1
        rung, qtype = key.split(":", 1)
        if qtype not in RUNG_TYPES[rung]:
            unlisted[key] = unlisted.get(key, 0) + 1
            continue
        by_stratum.setdefault(key, []).append(_id(r))
    quota, drawn = {}, {}
    for rung, types in RUNG_TYPES.items():
        keys = [rung + ":" + t for t in types]
        share = compare.allocate(PER_RUNG, {k: len(by_stratum.get(k, ())) for k in keys}, keys)
        quota.update(share)
    drawn = compare.draw_ids(by_stratum, quota, SEED)
    chosen = sorted(i for v in drawn.values() for i in v)
    return {"benchmark": BENCHMARK, "seed": SEED, "rule": "CAUSAL_PROBE_PLAN.md sections 2.1 and 2.4",
            "quota": quota, "drawn": {k: len(v) for k, v in drawn.items()},
            "ids": chosen, "population": {"counts": dict(sorted(counts.items()))},
            "unlisted_query_types": dict(sorted(unlisted.items()))}


def headline(pairs, rows, answers, unit_text=None) -> dict:
    """Accuracy, ABSTAIN counted wrong (the paper's measure), overall, by rung and by query
    type as drawn; coverage and accuracy on the answered items."""
    def acc(keep):
        sub = [(p, g) for (p, g), r in zip(pairs, rows) if keep(answers[r["item_id"]])]
        return metrics.accuracy(sub)
    rungs = sorted({answers[r["item_id"]]["rung"] for r in rows})
    types = sorted({answers[r["item_id"]]["query_type"] for r in rows})
    overall = metrics.accuracy(pairs)
    return {"comparability_note": COMPARABILITY_NOTE,
            "headline_measure": "accuracy, ABSTAIN counted wrong", "headline_value": overall["accuracy"],
            "accuracy": overall, "coverage": metrics.coverage(pairs),
            "by_rung": {k: acc(lambda a, k=k: a["rung"] == k) for k in rungs},
            "by_query_type": {k: acc(lambda a, k=k: a["query_type"] == k) for k in types},
            "confusion": metrics.confusion(pairs, CLASSES)}


if __name__ == "__main__":
    sys.exit(compare.main(sys.modules[__name__]))
