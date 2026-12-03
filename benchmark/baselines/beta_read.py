#!/usr/bin/env python3
"""The beta development readings' one scorer of record (D-1115; BETA_PREREG.md sections 3, 6, 10, 11, 12).

Three readings, each scored once (k = 1, logged before any score): ContraDoc contradoc_val34 (accuracy,
ABSTAIN wrong, cluster = document), SciTab A scitab_val2c (2-class macro-F1, a not-enough-info answer a
miss for its gold class, D-380, cluster = table) and SciTab B semtab_b30 (3-class macro-F1, cluster =
table). Three arms on the same items: Shimmer (exposed B3 batch entries), B1 (the B1 bundles' replay
passes, two groups) and the cloud arm (one cloud_reference.py run a group). It composes existing
functions only; no labelling and no metric of its own:

- Shimmer: gate_score.system_arm over the runs the batch entries resolve to (miss_diagnosis), every set
  item given a row through the scorer (judge_read.label_rows) as ABSTAIN, never every_item's CLEAR. In
  every arm an item not answered (missing, empty, refused, unparsed) is ABSTAIN, so counted wrong (D-1107).
- B1: pair_judge.finished_pass and judge_read.b1_rows per bundle, judge_read.label_rows, gate rows as
  gate_score.cloud_arm makes them, each group measured by gate_score.measure and chosen by
  choice_read.choose_group (D-554).
- Cloud: gate_score.cloud_arm per group on that group's OWN run folder; a group not run is recorded
  "not run" and never read as all-abstain; one group run is the comparator alone, said plainly (D-556).
- Coverage first (D-871): ABSTAIN, empty, refused, unparsed and missing are not answered; over 5 percent
  not answered gives that arm no figure, only its count.
- Interval of record: BCa paired cluster bootstrap (tools/score_negotiation.bca and _pair_bca), one part a
  cluster holding its (label, gold) counts, 10,000 resamples, seed 20261109, at 1 - 0.05/2^k split over
  the reading's two named claims. gate_score.compute's percentile interval and bar_a beside it, as
  information only.
- Chance (D-872, D-1115): 10,000 shuffles, seed 20261121, at cluster level: ContraDoc through
  tools/chance_test.permutation_p and paired_p as they are; SciTab a label shuffle within each table
  and a sign flip of whole tables.
- Bars (section 10): the point difference, in words, "at least 10 points above B1" or not, "at most 10
  points below the cloud" or not; indicator only on a beta validation set (section 4).

Gold is read only by tools/score_corpus.py through the adapters; the keys are paths handed in.

    py -3.12 -X utf8 benchmark/baselines/beta_read.py read --reading cd|st_a|st_b --set-file SET_IDS
        --keys KEY [KEY ...] (--b3-session SESSION [...] | --b3-runs RUNS.json)
        --b1-pass PROMPTS RUN [--b1-pass PROMPTS RUN ...]
        --cloud-prompts B1_PROMPTS [--cloud-direct RUN] [--cloud-reason RUN] --k 1 --out REPORT.json [--log LOG]

Prints counts and figures only; writes one JSON report and refuses to overwrite it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _path in (ROOT / "scripts", ROOT / "tools", HERE, HERE.parent / "adapters"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import chance_test  # noqa: E402
import gate_score  # noqa: E402
import score_negotiation as sn  # noqa: E402
from common import metrics  # noqa: E402

SCHEMA = "beta-read-v1"
READINGS = {
    "cd": {"benchmark": "contradoc", "set_name": "contradoc_val34", "setting": None, "cluster": "document",
           "sample": "34 documents in 34 groups (BETA_PREREG section 10; the 34 widen the interval against the planned 40)"},
    "st_a": {"benchmark": "scitab", "set_name": "scitab_val2c", "setting": "2-class", "cluster": "table",
             "sample": "95 claims in 23 tables (BETA_PREREG section 10)",
             "answer_form": "a not-enough-info answer is a miss for its gold class (D-380)"},
    "st_b": {"benchmark": "scitab", "set_name": "semtab_b30", "setting": "3-class", "cluster": "table",
             "sample": "338 claims in 30 tables (BETA_PREREG section 11)"},
}
# The level (D-395, BETA_PREREG section 3, D-1115 item 2): the k-th reading at 1 - 0.05/2^k, split over
# the reading's named claims; k = 1, so each claim's interval is two-sided at 1 - 0.025/2.
K = 1
FAMILY_ALPHA = 0.05
LEVEL = 1 - FAMILY_ALPHA / 2 ** K
CLAIMS = ("system against B1", "system against the cloud")
CLAIM_ALPHA = (1 - LEVEL) / len(CLAIMS)
CLAIM_LEVEL = 1 - CLAIM_ALPHA
RESAMPLES = 10000          # D-1115 item 1 (score_negotiation.RESAMPLES)
BOOTSTRAP_SEED = 20261109  # D-1115 item 1 (score_negotiation.SEED)
SHUFFLES = 10000           # D-872, D-1115 item 3 (chance_test.SHUFFLES)
CHANCE_SEED = 20261121     # D-872, D-1115 item 3 (chance_test.SEED)
COVERAGE_MAX = 0.05        # D-871: over 5 percent not answered, no figure
CLASS_FLOOR = 5            # section 10: a class below 5 rows gives its count only
GROUPS = ("judge_direct", "judge_reason")   # choice_read.COMPARATORS
ARMS = ("system", "b1", "cloud")
BAR_WORDS = {"b1": ("at least 10 points above B1", "not at least 10 points above B1"),
             "cloud": ("at most 10 points below the cloud", "not at most 10 points below the cloud")}
INDICATOR = ("indicator only: ContraDoc and SciTab 10-point bars are indicator only on any beta validation set "
             "(BETA_PREREG section 4); only the closed final sets can carry them")
MISSING = "missing"


def level_record() -> dict:
    return {"k": K, "family_alpha": FAMILY_ALPHA, "level": LEVEL, "claims": list(CLAIMS), "claim_alpha": CLAIM_ALPHA,
            "claim_interval_level": CLAIM_LEVEL, "rule": "1 - 0.05/2^k split over the reading's named claims (D-395, D-1115)"}


def _settled():
    """The constants are the decision's and the composed modules' own; refused when they drift."""
    if (sn.RESAMPLES, sn.SEED, chance_test.SHUFFLES, chance_test.SEED) != (RESAMPLES, BOOTSTRAP_SEED, SHUFFLES, CHANCE_SEED):
        raise ValueError("score_negotiation or chance_test no longer hold D-1115's resamples and seeds")


# ---------------------------------------------------------------------------
# the statistic on summed parts


def cluster_parts(rows):
    """(clusters, parts): one Counter of (label, gold) a cluster, clusters sorted."""
    by = {}
    for r in rows:
        by.setdefault(r["cluster"], Counter())[(r["label"], r["gold"])] += 1
    clusters = sorted(by)
    return clusters, [by[c] for c in clusters]


def _pairs(counted):
    return [pair for pair, n in sorted(counted.items()) for _ in range(int(n))]


def statistic(benchmark, setting):
    """The reading's measure on a summed part: gate_score.measure on the pairs the counts hold."""
    def stat(combined):
        if not combined:
            return None
        return gate_score.measure(benchmark, _pairs(combined), setting)
    return stat


def arm_interval(benchmark, setting, rows, resamples=RESAMPLES):
    _clusters, parts = cluster_parts(rows)
    est, lo, hi, undefined = sn.bca(statistic(benchmark, setting), parts, alpha=CLAIM_ALPHA, resamples=resamples,
                                    seed=BOOTSTRAP_SEED)
    return {"value": _r(est), "interval": [_r(lo), _r(hi)], "undefined_mass": undefined, "clusters": len(parts)}


def pair_interval(benchmark, setting, rows, other, resamples=RESAMPLES):
    clusters, a = cluster_parts(rows)
    clusters_b, b = cluster_parts(other)
    if clusters != clusters_b:
        raise ValueError("the two arms do not hold the same clusters")
    est, lo, hi, undefined = sn._pair_bca(statistic(benchmark, setting), list(zip(a, b)), CLAIM_ALPHA, resamples=resamples)
    return {"value": _r(est), "interval": [_r(lo), _r(hi)], "undefined_mass": undefined, "clusters": len(clusters)}


def _r(x):
    return None if x is None else round(x, 6)


# ---------------------------------------------------------------------------
# chance at cluster level


def _measure_fn(benchmark, setting):
    return lambda pred, gold: gate_score.measure(benchmark, list(zip(pred, gold)), setting)


def _cluster_order(clusters):
    """Each cluster's item positions, clusters in order of first appearance."""
    groups = {}
    for i, c in enumerate(clusters):
        groups.setdefault(c, []).append(i)
    return list(groups.values())


def within_cluster_p(pred, gold, clusters, fn, shuffles, seed):
    """(observed, p) of a label shuffle within each cluster, gold fixed, p = (1 + hits) / (N + 1)."""
    rng = random.Random(seed)
    observed = fn(pred, gold)
    order = _cluster_order(clusters)
    shuffled, hits = list(pred), 0
    for _ in range(shuffles):
        for idx in order:
            values = [pred[i] for i in idx]
            rng.shuffle(values)
            for i, v in zip(idx, values):
                shuffled[i] = v
        hits += fn(shuffled, gold) >= observed - 1e-12
    return observed, (1 + hits) / (shuffles + 1)


def cluster_paired_p(pred, other, gold, clusters, fn, shuffles, seed):
    """(difference, p) of a paired sign flip of whole clusters, two-sided, as chance_test.paired_p is per
    item (its seed + 1, its draw order): with one item a cluster it is paired_p."""
    rng = random.Random(seed + 1)
    observed = fn(pred, gold) - fn(other, gold)
    order = _cluster_order(clusters)
    hits = 0
    for _ in range(shuffles):
        a, b = list(pred), list(other)
        for idx in order:
            if rng.random() < 0.5:
                for i in idx:
                    a[i], b[i] = other[i], pred[i]
        hits += abs(fn(a, gold) - fn(b, gold)) >= abs(observed) - 1e-12
    return observed, (1 + hits) / (shuffles + 1)


def _aligned(rows):
    ordered = sorted(rows, key=lambda r: r["item_id"])
    return [r["label"] for r in ordered], [r["gold"] for r in ordered], [r["cluster"] for r in ordered]


def chance(benchmark, setting, rows, shuffles=SHUFFLES):
    pred, gold, clusters = _aligned(rows)
    fn = _measure_fn(benchmark, setting)
    if benchmark == "contradoc":
        observed, p = chance_test.permutation_p(pred, gold, fn, shuffles, CHANCE_SEED)
        test = "label shuffle over the documents (one item a cluster), tools/chance_test.permutation_p"
    else:
        observed, p = within_cluster_p(pred, gold, clusters, fn, shuffles, CHANCE_SEED)
        test = "label shuffle within each table"
    return {"figure": _r(observed), "p": _r(p), "shuffles": shuffles, "seed": CHANCE_SEED, "test": test}


def paired_chance(benchmark, setting, rows, other, shuffles=SHUFFLES):
    pred, gold, clusters = _aligned(rows)
    other_pred, other_gold, _c = _aligned(other)
    if other_gold != gold:
        raise ValueError("the two arms do not hold the same items and gold")
    fn = _measure_fn(benchmark, setting)
    if benchmark == "contradoc":
        diff, p = chance_test.paired_p(pred, other_pred, gold, fn, shuffles, CHANCE_SEED)
        test = "paired sign flip per document, two-sided, tools/chance_test.paired_p"
    else:
        diff, p = cluster_paired_p(pred, other_pred, gold, clusters, fn, shuffles, CHANCE_SEED)
        test = "paired sign flip of whole tables, two-sided"
    return {"difference": _r(diff), "p": _r(p), "shuffles": shuffles, "seed": CHANCE_SEED, "test": test}


# ---------------------------------------------------------------------------
# the three arms' rows


def keys_by_document(keys):
    """{document id: key path}, through the scorer's item_table (no gold)."""
    import doc_judge
    sc = doc_judge._score_corpus()
    out = {}
    for key in keys:
        doc = sc.item_table(key)["document_id"]
        if doc in out:
            raise ValueError("two keys name one document")
        out[doc] = key
    return out


def _listed(set_file, benchmark):
    return gate_score.set_items(set_file, benchmark)


def _keys_of(listed, by_key):
    docs = set(listed.values())
    if docs - set(by_key):
        raise ValueError("%d set documents have no key" % len(docs - set(by_key)))
    return sorted({str(by_key[d]) for d in docs})


def _gate_rows(scored, listed, spec):
    """Scored rows as gate rows, as gate_score.cloud_arm makes them."""
    rows = [{"item_id": r["item_id"], "cluster": listed[r["item_id"]], "label": spec.label(r["cls"]),
             "gold": spec.label(r["gold"])} for r in scored]
    if sorted(r["item_id"] for r in rows) != sorted(listed):
        raise ValueError("the scorer did not label every item of the set file")
    return rows


def b3_runs(sessions, benchmark, workdir):
    """({document: run folder}, entries with no run) from sealed batch session bundles: each B3 entry's
    seal names item <benchmark>_<document id> (system_test.entries' form); a paired B1 entry
    (ordinary_final_cloud.batch_schedule) is left to the B1 arm; anything else is refused."""
    import miss_diagnosis
    runs, no_run = {}, 0
    seen = set()
    for session in sessions:
        for position, folder in enumerate(sorted(Path(session, "batch").iterdir()), 1):
            if not folder.is_dir():
                continue
            item, arm = miss_diagnosis._entry_identity(folder)
            if arm == "B1":
                continue
            if arm != "B3" or not str(item or "").startswith(benchmark + "_"):
                raise ValueError("a batch entry that is neither a %s B3 entry nor a paired B1 entry: position %d in its batch folder"
                                 % (benchmark, position))
            document = str(item)[len(benchmark) + 1:]
            if document in seen:
                raise ValueError("two B3 batch entries for one document: position %d in its batch folder" % position)
            seen.add(document)
            resolved = miss_diagnosis.resolve_run(str(folder), Path(workdir) / folder.name)
            if resolved["run_dir"] is None:
                no_run += 1
                continue
            runs[document] = resolved["run_dir"]
    return runs, no_run


def shimmer_arm(benchmark, runs, by_key, set_file, out):
    """Shimmer's rows: gate_score.system_arm, then every set item without a label given a row through the
    scorer, counted missing (not answered)."""
    import judge_read
    _sha, listed = _listed(set_file, benchmark)
    if set(runs) - set(listed.values()):
        raise ValueError("a B3 run of a document outside the set file")
    keys = _keys_of(listed, by_key)
    rows = gate_score.system_arm(benchmark, runs, by_key, set_file)
    have = {r["item_id"] for r in rows}
    missing = sorted(set(listed) - have)
    spec = gate_score._adapter(benchmark).SPEC
    filled = []
    if missing:
        # ABSTAIN on every benchmark (BETA_PREREG section 10, D-1107: an empty answer counts wrong); never
        # system_test.every_item's CLEAR, which would score a missing ContraDoc item right on a negative gold
        done = judge_read.label_rows([{"document_id": listed[i], "item_id": i, "label": None} for i in missing],
                                     keys, out, set(), "system_no_label")
        fill = "ABSTAIN (counted wrong and not answered, D-1107, D-871)"
        filled = [{"item_id": r["item_id"], "cluster": listed[r["item_id"]], "label": spec.label(r["cls"]),
                   "gold": spec.label(r["gold"])} for r in done]
    else:
        fill = None
    rows = rows + filled
    if sorted(r["item_id"] for r in rows) != sorted(listed):
        raise ValueError("the scorer did not label every item of the set file")
    return {"rows": rows, "empty": {i: MISSING for i in missing}, "no_score": None,
            "record": {"documents_run": len(runs), "items_labelled": len(have), "items_without_label": len(missing),
                       "filled_as": fill}}


def _label_group(raw, listed, keys, spec, out, tag):
    ids = [r["item_id"] for r in raw]
    if len(ids) != len(set(ids)):
        raise ValueError("an item is answered twice in one group (two passes hold it)")
    if set(ids) - set(listed):
        raise ValueError("a pass holds an item outside the set file")
    empty = {r["item_id"]: (r.get("parse_failure") or "unparsed") for r in raw if r.get("abstain")}
    missing = sorted(set(listed) - set(ids))
    empty.update({i: MISSING for i in missing})
    import judge_read
    rows_in = list(raw) + [{"document_id": listed[i], "item_id": i, "label": None} for i in missing]
    scored = judge_read.label_rows(rows_in, keys, out, set(), tag)
    return _gate_rows(scored, listed, spec), empty


def _group_figures(benchmark, setting, rows):
    value = gate_score.measure(benchmark, [(r["label"], r["gold"]) for r in rows], setting)
    return {"items": len(rows), "abstain": sum(1 for r in rows if r["label"] == metrics.ABSTAIN),
            "accuracy": value, "macro_f1": value}


def _groups_record(groups, empties):
    return {g: ("not run" if g not in groups else
                {"value": _r(groups[g]["accuracy"]), "abstain": groups[g]["abstain"], "items": groups[g]["items"],
                 "not_answered": len(empties[g])}) for g in GROUPS}


def b1_arm(benchmark, passes, by_key, set_file, setting, out):
    """B1's rows: every bundle's replay pass (pair_judge.finished_pass, judge_read.b1_rows), each group's
    rows concatenated over the bundles and labelled through the scorer, the group chosen by
    choice_read.choose_group (D-554)."""
    import choice_read
    import judge_read
    import pair_judge
    _sha, listed = _listed(set_file, benchmark)
    keys = _keys_of(listed, by_key)
    spec = gate_score._adapter(benchmark).SPEC
    raw = {g: [] for g in GROUPS}
    for prompts, run in passes:
        value, seen, records = pair_judge.finished_pass(prompts, run)
        for r in judge_read.b1_rows(value, seen, records):
            if r["benchmark"] != benchmark or r["group"] not in raw:
                raise ValueError("a B1 pass holds a prompt of another benchmark or group")
            raw[r["group"]].append(r)
    groups, rows, empties = {}, {}, {}
    for g in GROUPS:
        rows[g], empties[g] = _label_group(raw[g], listed, keys, spec, out, "b1_" + g)
        groups[g] = _group_figures(benchmark, setting, rows[g])
    chosen = choice_read.choose_group(benchmark, groups)
    record = {"passes": len(passes), "group": chosen, "rule": "B1's comparator rule (D-554, choice_read.choose_group)",
              "groups": _groups_record(groups, empties)}
    if chosen is None:
        return {"rows": None, "empty": {}, "record": record,
                "no_score": "no B1 group is a comparator: each is past D-241's abstain floor"}
    return {"rows": rows[chosen], "empty": empties[chosen], "record": record, "no_score": None}


def _reply_reasons(benchmark, prompts, run, group):
    """Why each unanswered item of one cloud group gave no answer, by B1's own reply reader."""
    import doc_judge
    import judge_read
    import reply_records
    value = doc_judge.read_file(prompts)
    measurement = json.loads((Path(run) / doc_judge.MEASUREMENT_FILE).read_text(encoding="utf-8"))
    records = {r.get("call_id"): r for r in reply_records.records(Path(run) / "audit" / "model_replies")}
    by_prompt = {r["prompt_id"]: r for r in measurement.get("rows") or []}
    return {r["item_id"]: (r.get("parse_failure") or "unparsed") for r in judge_read.b1_rows(value, by_prompt, records)
            if r["group"] == group and r["benchmark"] == benchmark and r.get("abstain")}


def cloud_arm(benchmark, prompts, runs_by_group, by_key, set_file, setting):
    """The cloud arm: gate_score.cloud_arm per group on that group's own run folder. A group not run is
    recorded "not run"; with both run, choice_read.choose_group; with one run, that group, within D-241's
    abstain floor, said plainly (D-556)."""
    import choice_read
    import doc_judge
    groups, rows, empties = {}, {}, {}
    for g in GROUPS:
        run = (runs_by_group or {}).get(g)
        if run is None:
            continue
        rows[g] = gate_score.cloud_arm(benchmark, prompts, run, by_key, set_file, g, steering=False)
        reasons = _reply_reasons(benchmark, prompts, run, g)
        empties[g] = {r["item_id"]: reasons.get(r["item_id"], "abstain") for r in rows[g] if r["label"] == metrics.ABSTAIN}
        groups[g] = _group_figures(benchmark, setting, rows[g])
    record = {"groups": _groups_record(groups, empties), "rule": "B1's comparator rule (D-554, choice_read.choose_group)"}
    if not groups:
        record["group"] = None
        return {"rows": None, "empty": {}, "record": record, "no_score": "the cloud arm was not run: no group run"}
    if len(groups) == len(GROUPS):
        chosen = choice_read.choose_group(benchmark, groups)
    else:
        (only,) = groups
        chosen = only if groups[only]["abstain"] <= doc_judge.BAR_MAX_B1_ABSTAIN * groups[only]["items"] else None
        record["one_group"] = "only %s was run: the cloud figure comes from %s alone (D-556)" % (only, only)
    record["group"] = chosen
    if chosen is None:
        return {"rows": None, "empty": {}, "record": record,
                "no_score": "no cloud group is a comparator: each run group is past D-241's abstain floor"}
    return {"rows": rows[chosen], "empty": empties[chosen], "record": record, "no_score": None}


# ---------------------------------------------------------------------------
# the report


def _coverage(rows, listed, empty):
    not_answered = dict(empty)
    for r in rows:
        if r["label"] == metrics.ABSTAIN and r["item_id"] not in not_answered:
            not_answered[r["item_id"]] = "abstain"
    n = len(listed)
    return not_answered, n


def _per_class(benchmark, setting, rows):
    if benchmark != "scitab":
        return None
    pairs = [(r["label"], r["gold"]) for r in rows]
    head = gate_score._adapter(benchmark).headline(pairs, setting=setting)
    gold = Counter(g for _p, g in pairs)
    out = {}
    for c in head["per_class"]:
        n = gold.get(c["class"], 0)
        out[c["class"]] = ({"gold_rows": n, "f1": _r(c["f1"])} if n >= CLASS_FLOOR
                           else {"gold_rows": n, "note": "below %d rows: its count only" % CLASS_FLOOR})
    return out


def score(reading, set_file, arms, *, resamples=RESAMPLES, shuffles=SHUFFLES):
    """The reading's report from each arm's {rows (every set item) or None, empty {item: reason},
    record, no_score}. Coverage first, then the figure, its BCa interval and chance for each arm with
    one, then the two claims and the bars."""
    _settled()
    spec = READINGS[reading]
    benchmark, setting = spec["benchmark"], spec["setting"]
    set_sha256, listed = _listed(set_file, benchmark)
    report_arms, figured = {}, {}
    for name in ARMS:
        arm = arms.get(name) or {"rows": None, "empty": {}, "record": {}, "no_score": "not given"}
        entry = {"record": arm.get("record") or {}}
        rows = arm.get("rows")
        if rows is None:
            entry["figure"] = "no score: %s" % (arm.get("no_score") or "no rows")
            report_arms[name] = entry
            continue
        if sorted(r["item_id"] for r in rows) != sorted(listed) or any(r["cluster"] != listed[r["item_id"]] for r in rows):
            raise ValueError("arm %s does not hold exactly the set file's items under their clusters" % name)
        not_answered, n = _coverage(rows, listed, arm.get("empty") or {})
        share = len(not_answered) / n
        entry.update(items=n, clusters=len(set(listed.values())), not_answered=len(not_answered),
                     not_answered_share=_r(share), empty_by_reason=dict(sorted(Counter(not_answered.values()).items())),
                     empty_ids=sorted(not_answered),
                     empty_line="%d of %d empty (%.1f percent)" % (len(not_answered), n, 100 * share))
        if share > COVERAGE_MAX:
            entry["figure"] = ("no score: %d of %d not answered (%.1f percent), over %d percent (D-871)"
                               % (len(not_answered), n, 100 * share, round(100 * COVERAGE_MAX)))
            report_arms[name] = entry
            continue
        # every item not answered is ABSTAIN, wrong in gate_score.measure, in the figure, the BCa, the chance
        # tests and compute alike (D-1107), whatever label a loader gave it
        rows = [dict(r, label=metrics.ABSTAIN) if r["item_id"] in not_answered else r for r in rows]
        pairs = [(r["label"], r["gold"]) for r in rows]
        answered = [(r["label"], r["gold"]) for r in rows if r["item_id"] not in not_answered]
        entry.update(figure=_r(gate_score.measure(benchmark, pairs, setting)),
                     answered_only=_r(gate_score.measure(benchmark, answered, setting)) if answered else None,
                     interval=arm_interval(benchmark, setting, rows, resamples),
                     chance=chance(benchmark, setting, rows, shuffles), per_class=_per_class(benchmark, setting, rows))
        figured[name] = rows
        report_arms[name] = entry
    if len(figured) > 1:
        gate_score._check(figured)
    claims = {}
    for other, claim in (("b1", CLAIMS[0]), ("cloud", CLAIMS[1])):
        missing = [a for a in ("system", other) if a not in figured]
        if missing:
            claims[other] = {"claim": claim, "result": "no score: %s has no figure" % " and ".join(missing)}
            continue
        diff = gate_score.measure(benchmark, [(r["label"], r["gold"]) for r in figured["system"]], setting) - \
            gate_score.measure(benchmark, [(r["label"], r["gold"]) for r in figured[other]], setting)
        holds = round(diff, 9) >= gate_score.BAR_ABOVE_B1 if other == "b1" else round(diff, 9) >= -gate_score.BAR_BELOW_CLOUD
        words = BAR_WORDS[other][0 if holds else 1]
        claims[other] = {"claim": claim, "difference": _r(diff), "difference_points": round(100 * diff, 2),
                         "interval": pair_interval(benchmark, setting, figured["system"], figured[other], resamples),
                         "chance": paired_chance(benchmark, setting, figured["system"], figured[other], shuffles),
                         "bar": words, "bar_note": INDICATOR}
    information = None
    if "system" in figured and "b1" in figured:
        info = gate_score.compute(benchmark, figured, setting, draws=gate_score.draws_for(CLAIM_LEVEL), seed=gate_score.SEED,
                                  confidence=CLAIM_LEVEL)
        information = {"note": "gate_score.compute's percentile interval and bar_a, information only; the interval of record is the BCa",
                       "draws": info["draws"], "level": info["level"], "arms": info["arms"], "above_b1": info["above_b1"],
                       "against_cloud": info["against_cloud"]}
    return {"schema": SCHEMA, "reading": reading, "benchmark": benchmark, "set_name": spec["set_name"], "class_setting": setting,
            "set_sha256": set_sha256, "cluster": spec["cluster"],
            "measure": ("binary judgment accuracy, ABSTAIN wrong" if benchmark == "contradoc"
                        else "%s macro-F1, ABSTAIN wrong (D-380)" % setting),
            "answer_form": spec.get("answer_form"), "level": level_record(),
            "interval": {"method": "BCa paired cluster bootstrap (tools/score_negotiation.bca, _pair_bca), one part a cluster",
                         "resamples": resamples, "seed": BOOTSTRAP_SEED, "two_sided_level": CLAIM_LEVEL},
            "coverage_rule": "ABSTAIN, empty, refused, unparsed and missing are not answered; over 5 percent: no figure (D-871)",
            "arms": report_arms, "claims": claims, "percentile_information": information, "indicator": INDICATOR,
            "small_sample": "small sample: %d items in %d %ss; %s" % (len(listed), len(set(listed.values())), spec["cluster"],
                                                                      spec["sample"])}


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(reading, set_file, keys, out, *, b3_sessions=(), b3_runs_file=None, b1_passes=(), cloud_prompts=None,
         cloud_runs=None, k=None, log=None, resamples=RESAMPLES, shuffles=SHUFFLES):
    """The one read of a reading: k = 1 logged before any score, the three arms, the report written once."""
    if k != K:
        raise ValueError("one look per set (k = 1, BETA_PREREG section 10): k is 1, not %r" % (k,))
    if reading not in READINGS:
        raise ValueError("the reading is cd, st_a or st_b")
    out = Path(out)
    if out.exists():
        raise ValueError("the report file exists: a reading is written once")
    spec = READINGS[reading]
    benchmark, setting = spec["benchmark"], spec["setting"]
    declared = gate_score.declared_set(set_file, benchmark, spec["set_name"])
    if cloud_runs and not cloud_prompts:
        raise ValueError("a cloud run is read with its prompts file (--cloud-prompts)")
    line = "%s beta_read k=1 reading=%s set=%s set_sha256=%s logged before any score" % (
        time.strftime("%Y-%m-%dT%H:%M:%S%z"), reading, spec["set_name"], declared["set_sha256"])
    log = Path(log) if log else out.with_name(out.name + ".k1.log")
    with open(log, "a", encoding="utf-8") as stream:
        stream.write(line + "\n")
        stream.flush()
    print(line)
    with tempfile.TemporaryDirectory(prefix="shimmer_beta_read_") as work:
        work = Path(work)
        by_key = keys_by_document(keys)
        if b3_runs_file:
            runs = {d: Path(p) for d, p in json.loads(Path(b3_runs_file).read_text(encoding="utf-8")).items()}
            no_run = 0
        else:
            runs, no_run = b3_runs(b3_sessions, benchmark, work / "entries")
        system = shimmer_arm(benchmark, runs, by_key, set_file, work / "system")
        system["record"]["entries_without_run"] = no_run
        b1 = (b1_arm(benchmark, b1_passes, by_key, set_file, setting, work / "b1") if b1_passes
              else {"rows": None, "empty": {}, "record": {}, "no_score": "no B1 pass given"})
        cloud = cloud_arm(benchmark, cloud_prompts, cloud_runs or {}, by_key, set_file, setting)
        report = score(reading, set_file, {"system": system, "b1": b1, "cloud": cloud}, resamples=resamples, shuffles=shuffles)
    report.update(k_log=line, log_file=str(log), declared_set=declared,
                  modules={str(p.relative_to(ROOT)).replace("\\", "/"): _sha(p) for p in
                           (Path(__file__).resolve(), Path(gate_score.__file__).resolve(), Path(sn.__file__).resolve(),
                            Path(chance_test.__file__).resolve())})
    with open(out, "x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


def summary_lines(report):
    """Counts and figures only: no item id, label or gold."""
    lines = ["reading %s (%s, %s): %s" % (report["reading"], report["set_name"], report["measure"], report["small_sample"]),
             "level: k=%d, %d claims, each two-sided at %.4f" % (K, len(CLAIMS), CLAIM_LEVEL)]
    for name in ARMS:
        a = report["arms"][name]
        group = (a.get("record") or {}).get("group")
        fig = a.get("figure")
        text = fig if isinstance(fig, str) else "%.4f interval %s chance p %s" % (fig, a["interval"]["interval"], a["chance"]["p"])
        lines.append("%s%s: %s; %s" % (name, " (%s)" % group if group else "", text, a.get("empty_line", "no rows")))
    for other in ("b1", "cloud"):
        c = report["claims"][other]
        lines.append("%s: %s" % (c["claim"], c["result"] if "result" in c else "%+.4f interval %s chance p %s; %s" % (
            c["difference"], c["interval"]["interval"], c["chance"]["p"], c["bar"])))
    lines.append(report["indicator"])
    return lines


# A printed refusal keeps plain words and plain numbers only; any other token (an item, document or
# folder name a composed function put in its message, e.g. gate_score's "item %s ...", which is not
# edited) is printed as <id>, so a refusal carries no id.
_PLAIN = re.compile(r"[A-Za-z]+(?:'[a-z]+)?|[0-9]{1,6}(?:\.[0-9]+)?")


def refusal_text(exc):
    words = []
    for token in re.split(r"(\s+)", str(exc)):
        core = token.strip(".,:;()[]'\"")
        words.append(token if (not core or token.isspace() or _PLAIN.fullmatch(core)) else "<id>")
    return "%s: %s" % (type(exc).__name__, "".join(words))

def main(argv=None):
    parser = argparse.ArgumentParser(prog="beta_read.py", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("read")
    p.add_argument("--reading", required=True, choices=sorted(READINGS))
    p.add_argument("--set-file", required=True)
    p.add_argument("--keys", nargs="+", required=True)
    p.add_argument("--b3-session", action="append", default=[])
    p.add_argument("--b3-runs", help="a JSON {document id: run folder}, in place of --b3-session")
    p.add_argument("--b1-pass", nargs=2, action="append", default=[], metavar=("PROMPTS", "RUN"))
    p.add_argument("--cloud-prompts")
    p.add_argument("--cloud-direct")
    p.add_argument("--cloud-reason")
    p.add_argument("--k", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--log")
    args = parser.parse_args(argv)
    if bool(args.b3_session) == bool(args.b3_runs):
        print("beta_read stopped: give --b3-session or --b3-runs, one of them", file=sys.stderr)
        return 2
    try:
        report = read(args.reading, args.set_file, args.keys, args.out, b3_sessions=args.b3_session, b3_runs_file=args.b3_runs,
                      b1_passes=[tuple(x) for x in args.b1_pass], cloud_prompts=args.cloud_prompts,
                      cloud_runs={g: r for g, r in (("judge_direct", args.cloud_direct), ("judge_reason", args.cloud_reason)) if r},
                      k=args.k, log=args.log)
    except Exception as exc:
        print("beta_read stopped: %s" % refusal_text(exc), file=sys.stderr)
        return 4
    for line in summary_lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
